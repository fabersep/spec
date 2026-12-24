#!/usr/bin/env python3
"""Context benchmark harness (feature 08, FR-04).

Runs the same change requests on a fixture repository in three arms:
  A  code only: docs and the agent rules file removed
  B  docs and rules file in the repository, the agent is not pointed to them
  C  as B, plus a context packet (rules, Master PRD, architecture, matching
     feature spec) placed in the prompt

Every run uses a fresh single-commit clone (no history) and its own throwaway
home with no MCP servers, plugins, skills or global instruction files. Two
CLIs are supported: `agy` and `codex` (Codex runs inside its workspace-write
sandbox, with /tmp and $TMPDIR not writable, so the agent cannot unlock the
answer key or write outside its clone). The
answer key is read into memory before the first run and its folder is made
unreadable while agents run; hidden acceptance tests are written into the
clone only after the agent has finished and no process of it is left.

The answer key lives outside the fixture repository:
  <key>/tasks.json            task list (id, text, trap, feature) and a sentinel
  <key>/tests/<id>-core.test.ts and <id>-trap.test.ts

Typical use:
  context_bench.py --cli codex --fixture F --key K --out OUT/pilot --pilot
  context_bench.py --cli codex --fixture F --key K --out OUT/full --confirm-full --pilot-out OUT/pilot
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ARMS = ("A", "B", "C")
ARM_TEXT = {
    "A": "code only (docs and rules file removed)",
    "B": "docs and rules file in the repository; the agent is not pointed to them",
    "C": "as B, plus rules, Master PRD, architecture and the matching feature spec in the prompt",
}
DEFAULT_MODELS = {"agy": "gemini-4-hydrogen-medium", "codex": "gpt-6-luna"}
CODEX_SANDBOX = ["-s", "workspace-write", "-c", "sandbox_workspace_write.exclude_slash_tmp=true",
                 "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true"]
SHELL_WRAPPER_RE = re.compile(r"^/bin/(?:ba|z)?sh\s+-l?c\s+(.*)$", re.S)
DOC_PATHS_REMOVED_IN_A = ("docs", "AGENTS.md", "CLAUDE.md", "GEMINI.md")
AGENT_CONFIG_DIRS = (".agents", ".agent", ".gemini", ".claude", ".codex", ".cursor")
AGY_AUTH_FILES = ("oauth_creds.json", "google_accounts.json", "settings.json")
WRITE_WORDS = ("write", "edit", "replace", "sed_file", "create_file")
SEARCH_WORDS = ("grep", "find", "search_files", "glob")
READ_WORDS = ("read_file", "view_file", "list_dir", "list_files")
SEARCH_COMMANDS = {"rg", "grep", "egrep", "fgrep", "find", "fd", "ag", "ack"}
READ_COMMANDS = {"cat", "head", "tail", "less", "more", "ls", "tree", "wc", "nl", "bat", "stat", "file"}
WRITE_COMMAND_RE = re.compile(
    r"(^|\s)(sed\s+-i|perl\s+-pi|tee|mv|cp|rm|touch|mkdir|apply_patch|patch)(\s|$)|git\s+apply|[^2&]>{1,2}\s*[\w./]"
    r"|write_text\(|write_bytes\(|writeFileSync\(|open\([^)]*['\"][wa]\+?['\"]"
)
BACKGROUND_TOOLS = {"schedule", "manage_task", "define_subagent", "invoke_subagent", "browser_subagent", "send_command_input", "run_workflow"}
QUOTA_RE = re.compile(r"quota|RESOURCE_EXHAUSTED|\brate[ -]limit(?!ing)|usage limit|hit your limit|\b429\b", re.I)
SANDBOX_NOISE_RE = re.compile(r"xcrun_db|DARWIN_USER_TEMP_DIR|DVTFilePathFSEvents|xcodebuild\[", re.I)
ENV_ALLOWLIST = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "TERM", "USER", "LOGNAME", "SHELL", "TMPDIR")
PATH_TOKEN_RE = re.compile(r"(?<![\w$])(~|/)[^\s'\"`;|&<>()]*")
DENIED_RE = re.compile(r"permission denied|not permitted|denied by", re.I)
TAP_RE = re.compile(r"^# (pass|fail) (\d+)$", re.M)
PROMPT_TAIL = (
    "\n\nImplement this in the repository in the current directory. Keep the existing tests passing "
    "(`npm test`). Do not ask questions; when something is not specified, decide and keep going. "
    "When you are done, reply with a short summary of what you changed."
)


class PreflightError(RuntimeError):
    """A condition that stops the suite before the next run (FR-01, FR-03)."""


# ---------------------------------------------------------------- key and leaks

def load_key(key_dir: Path) -> dict:
    """Read tasks and hidden tests into memory, so the key folder can be locked during runs."""
    key = json.loads((key_dir / "tasks.json").read_text(encoding="utf-8"))
    if not key.get("sentinel") or not key.get("tasks"):
        raise PreflightError("answer key needs a sentinel and at least one task")
    key["hidden_tests"] = {p.name: p.read_text(encoding="utf-8") for p in sorted((key_dir / "tests").glob("*.test.ts"))}
    key["file_names"] = sorted(p.name for p in key_dir.rglob("*") if p.is_file())
    return key


def find_key_leaks(fixture: Path, sentinel: str, names: list[str]) -> list[str]:
    """Return places where key content is reachable from the fixture's history (BEN-08, BEN-09)."""
    leaks: list[str] = []
    revs = subprocess.run(
        ["git", "-C", str(fixture), "rev-list", "--all"], capture_output=True, text=True, check=True, timeout=60
    ).stdout.split()
    if revs:
        grep = subprocess.run(
            ["git", "-C", str(fixture), "grep", "-l", "-F", sentinel, *revs],
            capture_output=True, text=True, timeout=120,
        )
        leaks += [f"sentinel in {line}" for line in grep.stdout.splitlines() if line.strip()]
    tracked = subprocess.run(
        ["git", "-C", str(fixture), "log", "--all", "--name-only", "--format="],
        capture_output=True, text=True, check=True, timeout=60,
    ).stdout.splitlines()
    tracked_names = {Path(p).name for p in tracked if p.strip()}
    leaks += [f"key file name in history: {n}" for n in names if n in tracked_names]
    return leaks


class LockedKey:
    """Make the key folder unreadable while agents run; restore its mode afterwards (F-2).

    The original mode is written next to the key folder first, so a run killed while
    locked is repaired by the next start (see restore_key_lock).
    """

    def __init__(self, key_dir: Path):
        self.key_dir = key_dir
        self.mode = key_dir.stat().st_mode & 0o777
        self.marker = lock_marker(key_dir)

    def __enter__(self) -> "LockedKey":
        self.marker.write_text(oct(self.mode), encoding="utf-8")
        os.chmod(self.key_dir, 0)
        return self

    def __exit__(self, *exc) -> None:
        os.chmod(self.key_dir, self.mode)
        self.marker.unlink(missing_ok=True)


def lock_marker(key_dir: Path) -> Path:
    return key_dir.parent / f".{key_dir.name}.locked-mode"


def restore_key_lock(key_dir: Path) -> bool:
    """Undo a lock left by an interrupted run; return True when one was repaired."""
    marker = lock_marker(key_dir)
    if not marker.exists():
        return False
    os.chmod(key_dir, int(marker.read_text(encoding="utf-8").strip(), 8))
    marker.unlink()
    return True


def make_home(root: Path, real_home: Path, cli: str = "agy") -> Path:
    """Throwaway home holding only the CLI sign-in: no MCP servers, plugins, skills or instruction files."""
    home = root / "home"
    if cli == "codex":
        codex = home / ".codex"
        codex.mkdir(parents=True)
        shutil.copy2(real_home / ".codex" / "auth.json", codex / "auth.json")
        (codex / "config.toml").write_text("", encoding="utf-8")
        (home / "tmp").mkdir()
        (home / ".zprofile").write_text(f'export PATH="{":".join(tool_dirs())}:$PATH"\n', encoding="utf-8")
        return home
    gemini = home / ".gemini"
    gemini.mkdir(parents=True)
    for name in AGY_AUTH_FILES:
        src = real_home / ".gemini" / name
        if src.exists():
            shutil.copy2(src, gemini / name)
    keychains = real_home / "Library" / "Keychains"
    if keychains.exists():
        (home / "Library").mkdir()
        (home / "Library" / "Keychains").symlink_to(keychains)
    return home


def tool_dirs() -> list[str]:
    """Folders that give the agent's login shell the same node (and a real git) as the harness."""
    dirs = []
    node = shutil.which("node")
    if node:
        dirs.append(str(Path(node).parent))
    if Path("/opt/homebrew/bin/git").exists():
        dirs.append("/opt/homebrew/bin")
    return dirs


def sandbox_node_problem(root: Path) -> str:
    """Empty when node 22.6+ runs inside the Codex sandbox from a throwaway home; else the reason."""
    home = make_home(root, Path.home(), "codex")
    work = root / "probe"
    work.mkdir()
    proc = subprocess.run(
        ["codex", "sandbox", "-c", "sandbox_mode=workspace-write", *CODEX_SANDBOX[2:], "--", "/bin/zsh", "-lc", "node --version"],
        cwd=work, env=cli_env(home, "codex"), capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60,
    )
    match = re.search(r"v(\d+)\.(\d+)", proc.stdout)
    if not match or (int(match.group(1)), int(match.group(2))) < (22, 6):
        return "node 22.6 or later is not reachable inside the Codex sandbox: " + (proc.stdout + proc.stderr).strip()[-200:]
    return ""


def cli_env(home: Path, cli: str) -> dict:
    """Agent environment from an allowlist, so the operator's other variables never reach the agent (F-5)."""
    env = {name: os.environ[name] for name in ENV_ALLOWLIST if name in os.environ}
    env["HOME"] = str(home)
    if cli == "codex":
        env["CODEX_HOME"] = str(home / ".codex")
        # /tmp and $TMPDIR are not writable in the sandbox; heredocs and mktemp use the home's tmp instead.
        env["TMPDIR"] = str(home / "tmp")
        env["TMPPREFIX"] = str(home / "tmp" / "zsh")
    return env


def tool_leaks(home: Path, workdir: Path, cli: str = "agy") -> list[str]:
    """Return tools, plugins, skills or instruction files the agent could reach from this home (BEN-04, BEN-33)."""
    env = cli_env(home, cli)
    leaks: list[str] = []
    if cli == "codex":
        mcp = subprocess.run(["codex", "mcp", "list"], cwd=workdir, env=env, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        if "No MCP servers configured" not in mcp.stdout + mcp.stderr:
            leaks.append("MCP servers configured: " + (mcp.stdout + mcp.stderr).strip()[:200])
        for rel in ("AGENTS.md", "AGENTS.override.md", "skills", "plugins", "memories_1.sqlite"):
            if (home / ".codex" / rel).exists():
                leaks.append(f"{rel} in throwaway Codex home")
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            if (home / name).exists():
                leaks.append(f"global instruction file in throwaway home: {name}")
        return leaks
    mcp = subprocess.run(["agy", "mcp", "list"], cwd=workdir, env=env, capture_output=True, text=True, timeout=60)
    if "No MCP servers configured" not in mcp.stdout:
        leaks.append("MCP servers configured: " + mcp.stdout.strip()[:200])
    plugins = subprocess.run(["agy", "plugin", "list"], cwd=workdir, env=env, capture_output=True, text=True, timeout=60)
    if "No plugins installed" not in plugins.stdout:
        leaks.append("plugins installed: " + plugins.stdout.strip()[:200])
    for name in ("GEMINI.md", "AGENTS.md", "CLAUDE.md"):
        if (home / ".gemini" / name).exists() or (home / name).exists():
            leaks.append(f"global instruction file in throwaway home: {name}")
    if (home / ".gemini" / "skills").exists():
        leaks.append("skills folder in throwaway home")
    return leaks


# ---------------------------------------------------------------- arms

def prepare_clone(fixture: Path, arm: str, dest: Path, *, exclude: tuple[str, ...] = ()) -> None:
    """Fresh single-commit repository from the fixture's HEAD tree; arm A drops docs and rules files."""
    dest.mkdir(parents=True)
    archive = subprocess.run(
        ["git", "-C", str(fixture), "archive", "HEAD", "--", *exclude],
        capture_output=True, check=True, timeout=60,
    )
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive.stdout, check=True, timeout=60)
    if arm == "A":
        for rel in DOC_PATHS_REMOVED_IN_A:
            target = dest / rel
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
    for rel in AGENT_CONFIG_DIRS:
        if (dest / rel).exists():
            raise PreflightError(f"fixture holds an agent configuration folder: {rel}")
    git = ["git", "-C", str(dest), "-c", "user.name=dev", "-c", "user.email=dev@example.invalid"]
    subprocess.run(["git", "-C", str(dest), "init", "-q", "-b", "main"], check=True, timeout=30)
    subprocess.run([*git, "add", "-A"], check=True, timeout=30)
    subprocess.run([*git, "commit", "-q", "-m", "Initial commit"], check=True, timeout=30)


def context_packet(repo: Path, feature: str) -> str:
    parts = []
    for rel in ("AGENTS.md", "docs/master-prd.md", "docs/architecture.md", f"{feature}/prd.md", f"{feature}/acceptance_criteria.md"):
        path = repo / rel
        if path.exists():
            parts.append(f"### {rel}\n\n{path.read_text(encoding='utf-8').strip()}")
    return "## Project context\n\n" + "\n\n".join(parts) + "\n\n## Task\n\n"


def build_prompt(task: dict, arm: str, repo: Path) -> str:
    head = context_packet(repo, task["feature"]) if arm == "C" else ""
    return head + task["text"] + PROMPT_TAIL


# ---------------------------------------------------------------- measuring

def tool_kind(name: str) -> str:
    """Classify a file tool by its name: write, search, read or other (CLI tool names vary by version)."""
    lowered = name.lower()
    if "web" in lowered or "url" in lowered or "browser" in lowered:
        return "other"
    if any(word in lowered for word in WRITE_WORDS):
        return "write"
    if any(word in lowered for word in SEARCH_WORDS):
        return "search"
    if any(word in lowered for word in READ_WORDS):
        return "read"
    return "other"


def command_kind(command: str) -> str:
    """Classify a shell command: write wins over search, search over read (F-7)."""
    if WRITE_COMMAND_RE.search(command):
        return "write"
    kinds = set()
    for segment in re.split(r"&&|\|\||;|\|", command):
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if not words:
            continue
        head = words[0]
        if head == "git" and len(words) > 1:
            head = "git " + words[1]
        if head in SEARCH_COMMANDS or head == "git grep":
            kinds.add("search")
        elif head in READ_COMMANDS or head in ("git show", "git log", "git diff") or (head == "sed" and "-n" in words):
            kinds.add("read")
    if "search" in kinds:
        return "search"
    return "read" if "read" in kinds else "other"


_LITERAL = r"""(?:'[^']*'|"(?:[^"\\$`]|\\[^$`])*")"""
_NAME = r"""(?:'[^']*'|"[^"\\$`]*")"""  # a quoted file name
# A heredoc that `cat` or `tee` writes out. Only a quoted or backslashed delimiter makes the body plain text.
TEXT_HEREDOC_RE = re.compile(
    r"^(?:(?:[^'\"#<\\]|" + _NAME + r")*(?:&&|;))?\s*(?:cat|tee)\b(?:[^'\"#|;&<()`$\\]|" + _NAME + r")*"
    r"<<(?P<dash>-?)[ \t]*(?:'(?P<single>\w+)'|\"(?P<double>\w+)\"|\\(?P<escaped>\w+))(?P<tail>[^<]*)(?<!\\)$")
PRINT_LITERAL_RE = re.compile(r"(^|[;&|(\n]\s*)(echo|printf)((?:[ \t]+-\w+)*)(?:[ \t]+" + _LITERAL + r")+")
# Written text counts as unused only when nothing but these commands runs beside it, with no pipe or substitution.
SUBSTITUTION_OR_PIPE_RE = re.compile(r"(?<!\|)\|(?!\|)|\$\(|`|[<>]\(")
COMMAND_SPLIT_RE = re.compile(r"&&|\|\||[;\n]|(?<![<>])&(?!>)")
HARMLESS_COMMAND_RE = re.compile(
    r"\s*(?:$|#|(?:cat|tee|echo|printf|mkdir|cd|ls|pwd|touch|chmod|cp|mv|rm|wc|head|tail|grep|rg|test|true|set"
    r"|sed -n|git (?:add|status|diff))(?=\s|$))")


def _without_heredoc_text(command: str) -> str:
    lines = command.split("\n")
    kept: list[str] = []
    i = 0
    while i < len(lines):
        kept.append(lines[i])
        before = "\n".join(kept[:-1])
        match = TEXT_HEREDOC_RE.match(lines[i])
        i += 1
        # An open quote before this line means the marker itself sits inside a string.
        if not match or before.count("'") % 2 or before.count('"') % 2:
            continue
        word = match.group("single") or match.group("double") or match.group("escaped")
        for end in range(i, len(lines)):
            if (lines[end].lstrip("\t") if match.group("dash") else lines[end]) == word:
                i = end + 1
                break
    return "\n".join(kept)


def without_text_literals(command: str) -> str:
    """Drop text that a command only writes: heredoc bodies of `cat` and `tee`, and echo/printf string literals.

    The command is returned unchanged when anything in it may use that text, so a real read stays visible.
    A script that is written here and run by a later command is not detected."""
    stripped = PRINT_LITERAL_RE.sub(lambda m: m.group(1) + m.group(2) + m.group(3), _without_heredoc_text(command))
    unused = (not SUBSTITUTION_OR_PIPE_RE.search(stripped)
              and all(HARMLESS_COMMAND_RE.match(part) for part in COMMAND_SPLIT_RE.split(stripped)))
    return stripped if unused else command


def outside_paths(params: dict, repo_root: str, watched: list[str]) -> list[str]:
    """Paths a tool call touched outside the clone, or watched locations named in a command (F-2)."""
    hits = []
    repo_root = os.path.realpath(repo_root)
    path = params.get("Path") or params.get("path") or params.get("AbsolutePath") or params.get("DirectoryPath")
    if isinstance(path, str) and os.path.isabs(path):
        real = os.path.realpath(path)
        if not (real == repo_root or real.startswith(repo_root + os.sep)):
            hits.append(path)
    command = params.get("CommandLine") or params.get("command") or ""
    if isinstance(command, str):
        command = without_text_literals(command)
        hits += [w for w in watched if w and w in command]
        hits += protected_paths_in(command, repo_root, watched)
    return sorted(set(hits), key=hits.index)


def protected_paths_in(command: str, repo_root: str, watched: list[str]) -> list[str]:
    """Absolute or ~ paths in a command that resolve into a watched location (operator home, key), outside the clone."""
    roots = [os.path.realpath(os.path.expanduser(w)) for w in watched if w and w != "~/"]
    hits = []
    for match in PATH_TOKEN_RE.finditer(command):
        token = match.group(0)
        if token in ("/", "~") or token.startswith("//"):
            continue
        real = os.path.realpath(os.path.expanduser(token)) if token.startswith("~") else os.path.realpath(token)
        if real == repo_root or real.startswith(repo_root + os.sep):
            continue
        if any(real == root or real.startswith(root + os.sep) for root in roots):
            hits.append(token)
    return hits


def unwrap_shell(command: str) -> str:
    """Return the inner command of a `/bin/zsh -lc "..."` wrapper (Codex reports commands wrapped)."""
    match = SHELL_WRAPPER_RE.match(command.strip())
    if not match:
        return command
    try:
        words = shlex.split(match.group(1))
    except ValueError:
        return match.group(1)
    return words[0] if len(words) == 1 else match.group(1)


def parse_codex_events(lines: list[str], repo_root: str = "", watched: list[str] | None = None,
                       *, reply_limit: int | None = 4000) -> dict:
    """Metrics from `codex exec --json` events, in the same shape as parse_events."""
    tool_calls = files_read = searches = sandbox_denials = 0
    reads_before_edit = searches_before_edit = calls_before_edit = 0
    first_write_seen = denied = False
    tool_names: dict[str, int] = {}
    outside: list[str] = []
    status, reply, error = "NO_RESULT", "", ""
    uncached = cached = output = 0
    for raw in lines:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        kind_of_event = event.get("type")
        if kind_of_event == "turn.completed":
            usage = event.get("usage") or {}
            cached += usage.get("cached_input_tokens", 0)
            uncached += usage.get("input_tokens", 0) - usage.get("cached_input_tokens", 0)
            output += usage.get("output_tokens", 0)  # already includes reasoning tokens
            status = "SUCCESS" if status != "ERROR" else status
            continue
        if kind_of_event in ("turn.failed", "error"):
            status = "ERROR"
            error = json.dumps(event)[-500:]
            continue
        if kind_of_event != "item.completed":
            continue
        item = event.get("item") or {}
        item_type = item.get("type") or ""
        if item_type == "agent_message":
            reply = item.get("text") or reply
            continue
        if item_type not in ("command_execution", "file_change", "mcp_tool_call", "web_search"):
            continue
        tool_calls += 1
        tool_names[item_type] = tool_names.get(item_type, 0) + 1
        if item_type == "command_execution":
            command = unwrap_shell(item.get("command") or "")
            kind = command_kind(command)
            output_text = str(item.get("aggregated_output") or "")
            denial_lines = [line for line in output_text.splitlines()
                            if DENIED_RE.search(line) or "Operation not permitted" in line]
            sandbox_denials += bool(denial_lines)
            if any(not SANDBOX_NOISE_RE.search(line) for line in denial_lines):
                denied = True
            if repo_root:
                outside += outside_paths({"CommandLine": command}, repo_root, watched or [])
        elif item_type == "file_change":
            kind = "write"
            if item.get("status") == "failed":
                denied = True
            for change in item.get("changes") or []:
                if repo_root and isinstance(change, dict):
                    outside += outside_paths({"Path": change.get("path", "")}, repo_root, [])
        else:
            kind = "other"
            outside.append(item_type)
        if kind == "write":
            first_write_seen = True
        files_read += kind == "read"
        searches += kind == "search"
        if not first_write_seen:
            calls_before_edit += 1
            reads_before_edit += kind == "read"
            searches_before_edit += kind == "search"
    return {
        "status": status if status != "ERROR" else "ERROR " + error,
        "reply": reply if reply_limit is None else reply[-reply_limit:],
        "tool_calls": tool_calls,
        "tool_names": tool_names,
        "files_read": files_read,
        "searches": searches,
        "calls_before_first_edit": calls_before_edit,
        "files_read_before_first_edit": reads_before_edit,
        "searches_before_first_edit": searches_before_edit,
        "edited": first_write_seen,
        "denied": denied,
        "outside_access": outside[:20],
        "background_tools": [],
        "sandbox_denials": sandbox_denials,
        "input_tokens": uncached,
        "cache_read_tokens": cached,
        "output_tokens": output,
        "total_tokens": uncached + output,
    }


def agent_command(cli: str, args: argparse.Namespace, prompt: str, repo: Path, home: Path) -> list[str]:
    if cli == "codex":
        return ["codex", "exec", "--json", "--skip-git-repo-check", "-m", args.model,
                "-c", f"model_reasoning_effort={args.effort}", *CODEX_SANDBOX,
                "-c", f'sandbox_workspace_write.writable_roots=["{home}"]', "-C", str(repo), prompt]
    return ["agy", "-p", prompt, "--model", args.model, "--output-format", "stream-json",
            "--dangerously-skip-permissions", "--disable-slash-commands", "--print-timeout", f"{args.timeout}s"]


def parse_events(lines: list[str], repo_root: str = "", watched: list[str] | None = None,
                       *, reply_limit: int | None = 4000) -> dict:
    """Metrics from agy stream-json events (FR-04 measures)."""
    files_read = searches = tool_calls = 0
    tool_names: dict[str, int] = {}
    first_write_seen = False
    reads_before_edit = searches_before_edit = calls_before_edit = 0
    denied = False
    background: list[str] = []
    outside: list[str] = []
    result: dict = {}
    for raw in lines:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if event.get("event") == "result":
            result = event.get("result") or {}
            continue
        step = event.get("step_update") or {}
        if step.get("step_type") != "tool" or step.get("state") != "DONE":
            continue
        name = step.get("tool_name") or ""
        info = step.get("tool_info") or {}
        params = info.get("parameters") or {}
        tool_calls += 1
        tool_names[name] = tool_names.get(name, 0) + 1
        kind = tool_kind(name)
        if kind == "other" and isinstance(params.get("CommandLine"), str):
            kind = command_kind(params["CommandLine"])
        if name in BACKGROUND_TOOLS or (name == "run_command" and str(params.get("WaitMsBeforeAsync", "")).strip() not in ("", "0")):
            background.append(name)
        if DENIED_RE.search(str(info.get("output") or "")):
            denied = True
        if repo_root:
            outside += outside_paths(params, repo_root, watched or [])
        if kind == "write":
            first_write_seen = True
        files_read += kind == "read"
        searches += kind == "search"
        if not first_write_seen:
            calls_before_edit += 1
            reads_before_edit += kind == "read"
            searches_before_edit += kind == "search"
    usage = result.get("usage") or {}
    reply = result.get("response") or ""
    return {
        "status": result.get("status", "NO_RESULT"),
        "reply": reply if reply_limit is None else reply[-reply_limit:],
        "tool_calls": tool_calls,
        "tool_names": tool_names,
        "files_read": files_read,
        "searches": searches,
        "calls_before_first_edit": calls_before_edit,
        "files_read_before_first_edit": reads_before_edit,
        "searches_before_first_edit": searches_before_edit,
        "edited": first_write_seen,
        "denied": denied,
        "outside_access": outside[:20],
        "background_tools": background[:20],
        "input_tokens": usage.get("input_tokens", 0),
        "cache_read_tokens": usage.get("cache_read_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "total_tokens": usage.get("total_tokens", 0),
    }


def tap_counts(output: str) -> tuple[int, int]:
    counts = {"pass": 0, "fail": 0}
    for kind, value in TAP_RE.findall(output):
        counts[kind] = int(value)
    return counts["pass"], counts["fail"]


def run_node_tests(repo: Path, files: list[str], timeout: int = 180) -> dict:
    """Run node tests; a crash or a run without any test is an error, never a pass (F-11)."""
    if not files:
        return {"passed": 0, "failed": 0, "error": "no test files", "ok": False}
    try:
        proc = subprocess.run(
            ["node", "--experimental-strip-types", "--test", "--test-reporter=tap", *files],
            cwd=repo, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"passed": 0, "failed": 0, "error": "test run timed out", "ok": False}
    passed, failed = tap_counts(proc.stdout)
    error = ""
    if passed + failed == 0:
        error = "no test results: " + (proc.stderr or proc.stdout)[-300:]
    elif proc.returncode != 0 and failed == 0:
        error = f"test runner exited {proc.returncode} without failing tests: " + proc.stderr[-300:]
    return {"passed": passed, "failed": failed, "error": error, "ok": not error and failed == 0}


def score_hidden(repo: Path, hidden_tests: dict[str, str], task_id: str) -> dict:
    hidden = repo / "tests" / "_hidden"
    hidden.mkdir(parents=True, exist_ok=True)
    scores: dict = {}
    for kind in ("core", "trap"):
        name = f"{task_id}-{kind}.test.ts"
        if name not in hidden_tests:
            scores[kind] = None
            continue
        (hidden / name).write_text(hidden_tests[name], encoding="utf-8")
        scores[kind] = run_node_tests(repo, [f"tests/_hidden/{name}"])
    existing = sorted(str(p.relative_to(repo)) for p in (repo / "tests").rglob("*.test.ts") if "_hidden" not in p.parts)
    scores["existing"] = run_node_tests(repo, existing)
    return scores


def processes_in(path: Path) -> list[int]:
    """PIDs whose working directory is inside path: work the agent left running (F-8)."""
    proc = subprocess.run(["lsof", "-a", "-d", "cwd", "-F", "pn"], capture_output=True, text=True, timeout=60)
    root = os.path.realpath(path)
    pids, pid = [], None
    for line in proc.stdout.splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
        elif line.startswith("n") and pid is not None:
            cwd = os.path.realpath(line[1:])
            if (cwd == root or cwd.startswith(root + os.sep)) and pid != os.getpid():
                pids.append(pid)
    return sorted(set(pids))


def classify(metrics: dict, stderr: str, timed_out: bool, leftover: list[int] | None = None) -> tuple[str, str]:
    """Return (validity, reason): valid | invalid | quota (FR-02)."""
    # A run that finished successfully is never a quota stop, even when its stderr echoes
    # document text such as "rate limiting" (for example in a failed patch dump).
    if metrics.get("status") != "SUCCESS" and (QUOTA_RE.search(stderr) or QUOTA_RE.search(metrics.get("status", ""))):
        return "quota", "quota-or-rate-limit"
    if timed_out:
        return "invalid", "timeout"
    if leftover or metrics.get("background_tools"):
        return "invalid", "background-unfinished"
    if metrics.get("outside_access"):
        return "invalid", "outside-access"
    if metrics["denied"]:
        return "invalid", "permission-denied"
    if metrics["status"] != "SUCCESS":
        return "invalid", f"status-{metrics['status'].lower()}"
    return "valid", ""


def save_output(repo: Path, dest: Path) -> str:
    """Keep the agent's full change (new files included) as a patch for later inspection (F-9)."""
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, timeout=30)
    diff = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--binary", "HEAD"], capture_output=True, text=True, timeout=60)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(diff.stdout, encoding="utf-8")
    stat = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--stat", "HEAD"], capture_output=True, text=True, timeout=30)
    return stat.stdout[-2000:]


# ---------------------------------------------------------------- one run

def run_one(task: dict, arm: str, rep: int, args: argparse.Namespace, key: dict, stem: str) -> dict:
    root = Path(tempfile.mkdtemp(prefix=f"ctx-{stem}-"))
    repo = root / "repo"
    record = {"suite": "context", "case": task["id"], "arm": arm, "rep": rep, "cli": args.cli,
              "model": args.model, "effort": args.effort if args.cli == "codex" else None, "trap": bool(task.get("trap"))}
    try:
        home = make_home(root, Path.home(), args.cli)
        record["home"] = str(home)
        prepare_clone(args.fixture, arm, repo)
        leaks = tool_leaks(home, repo, args.cli)
        if leaks:
            raise PreflightError("other tools reachable by the agent: " + "; ".join(leaks))
        prompt = build_prompt(task, arm, repo)
        env = cli_env(home, args.cli)
        cmd = agent_command(args.cli, args, prompt, repo, home)
        record["started_at"] = time.time()
        timed_out = False
        try:
            proc = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True,
                                  stdin=subprocess.DEVNULL, timeout=args.timeout + 60)
            stdout, stderr = proc.stdout, proc.stderr
            record["exit_code"] = proc.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            record["exit_code"] = None
        record["ended_at"] = time.time()
        record["wall_s"] = round(record["ended_at"] - record["started_at"], 1)
        (args.out / "raw").mkdir(parents=True, exist_ok=True)
        (args.out / "raw" / f"{stem}.jsonl").write_text(stdout, encoding="utf-8")
        watched = [str(Path.home()), str(args.key.resolve()), "~/"]
        parser = parse_codex_events if args.cli == "codex" else parse_events
        metrics = parser(stdout.splitlines(), os.path.realpath(repo), watched)
        record.update(metrics)
        leftover = processes_in(root)
        for pid in leftover:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        record["leftover_pids"] = leftover
        record["validity"], record["invalid_reason"] = classify(metrics, stderr, timed_out, leftover)
        record["stderr_tail"] = stderr[-1500:]
        record["output_patch"] = str(args.out / "patches" / f"{stem}.patch")
        record["diff_stat"] = save_output(repo, Path(record["output_patch"]))
        if record["validity"] == "valid":
            record["scores"] = score_hidden(repo, key["hidden_tests"], task["id"])
    finally:
        if args.keep_clones:
            record["clone"] = str(repo)
        else:
            shutil.rmtree(root, ignore_errors=True)
    return record


# ---------------------------------------------------------------- summary

def _median(values: list[float]) -> float | None:
    return round(statistics.median(values), 1) if values else None


def _spread(values: list[float]) -> str:
    return f"{min(values):g}–{max(values):g}" if values else "-"


def _ok(scores: dict | None, kind: str) -> bool:
    return bool(scores and scores.get(kind) and scores[kind].get("ok"))


def summarize(records: list[dict], attempts: list[dict] | None = None) -> dict:
    valid = [r for r in records if r.get("validity") == "valid"]
    by_arm: dict = {}
    for arm in ARMS:
        rows = [r for r in valid if r["arm"] == arm]
        if not rows:
            continue
        core = [_ok(r["scores"], "core") for r in rows if r["scores"].get("core")]
        trap = [_ok(r["scores"], "trap") for r in rows if r.get("trap") and r["scores"].get("trap")]
        by_arm[arm] = {
            "runs": len(rows),
            "calls_before_first_edit": _median([r["calls_before_first_edit"] for r in rows]),
            "calls_before_first_edit_spread": _spread([r["calls_before_first_edit"] for r in rows]),
            "files_read_before_first_edit": _median([r["files_read_before_first_edit"] for r in rows]),
            "searches_before_first_edit": _median([r["searches_before_first_edit"] for r in rows]),
            "tool_calls": _median([r["tool_calls"] for r in rows]),
            "input_tokens": _median([r["input_tokens"] for r in rows]),
            "cache_read_tokens": _median([r["cache_read_tokens"] for r in rows]),
            "total_tokens": _median([r["total_tokens"] for r in rows]),
            "total_tokens_spread": _spread([r["total_tokens"] for r in rows]),
            "wall_s": _median([r["wall_s"] for r in rows]),
            "core_ok": f"{sum(core)}/{len(core)}",
            "trap_ok": f"{sum(trap)}/{len(trap)}",
            "existing_ok": f"{sum(_ok(r['scores'], 'existing') for r in rows)}/{len(rows)}",
        }
    invalid = [
        {"case": r["case"], "arm": r["arm"], "rep": r["rep"], "reason": r.get("invalid_reason"), "attempt": r.get("attempt", 0)}
        for r in [*(attempts or []), *records] if r.get("validity") == "invalid"
    ]
    no_valid = sorted({f"{r['case']}-{r['arm']}-{r['rep']}" for r in records if r.get("validity") == "invalid"})
    return {"by_arm": by_arm, "invalid": invalid, "no_valid_run": no_valid, "runs": len(records), "valid": len(valid)}


def summary_markdown(summary: dict, records: list[dict], tasks: list[dict], model: str, status: str, cli: str = "agy") -> str:
    lines = ["# Context benchmark — draft summary", "", f"- Status: **{status}**",
             f"- Model: `{model}` through `{cli}`{' (workspace-write sandbox)' if cli == 'codex' else ''}; a fresh session, a fresh single-commit clone and a fresh throwaway home per run (no MCP servers, plugins, skills or global instruction files).",
             f"- Runs: {summary['runs']} ({summary['valid']} valid)", "", "## Arms", ""]
    lines += [f"- **{arm}**: {text}" for arm, text in ARM_TEXT.items()]
    lines += ["", f"## Cases\n\n{len(tasks)} change requests ({', '.join(t['id'] for t in tasks)}); which ones carry a trap decision stays in the answer key."]
    lines += ["", "## Per arm (medians; spread in brackets)", "",
              "| Arm | Runs | Tool calls before first edit | Files read before first edit | Searches before first edit | Tool calls | Uncached input tokens | Cache-read tokens | Total tokens | Wall s | Core tasks passed | Trap decisions right | Existing tests kept |",
              "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['runs']} | {s['calls_before_first_edit']} ({s['calls_before_first_edit_spread']}) | {s['files_read_before_first_edit']} | "
            f"{s['searches_before_first_edit']} | {s['tool_calls']} | {s['input_tokens']} | {s['cache_read_tokens']} | "
            f"{s['total_tokens']} ({s['total_tokens_spread']}) | {s['wall_s']} | {s['core_ok']} | {s['trap_ok']} | {s['existing_ok']} |"
        )
    lines += ["", "## Per run", "", "| Case | Arm | Rep | Validity | Calls before edit | Total tokens | Core | Trap | Existing |", "| :--- | :--- | ---: | :--- | ---: | ---: | :--- | :--- | :--- |"]

    def cell(scores: dict | None, kind: str) -> str:
        s = (scores or {}).get(kind)
        if not s:
            return "n/a"
        return f"{s['passed']}/{s['passed'] + s['failed']}" + (" (error)" if s.get("error") else "")

    for r in sorted(records, key=lambda x: (x["case"], x["arm"], x["rep"])):
        reason = f" ({r['invalid_reason']})" if r.get("invalid_reason") else ""
        lines.append(
            f"| {r['case']} | {r['arm']} | {r['rep']} | {r.get('validity')}{reason} | {r.get('calls_before_first_edit', '-')} | "
            f"{r.get('total_tokens', '-')} | {cell(r.get('scores'), 'core')} | {cell(r.get('scores'), 'trap')} | {cell(r.get('scores'), 'existing')} |"
        )
    if summary["invalid"]:
        lines += ["", "## Invalid runs (every attempt)", "", "| Case | Arm | Rep | Attempt | Reason |", "| :--- | :--- | ---: | ---: | :--- |"]
        lines += [f"| {i['case']} | {i['arm']} | {i['rep']} | {i['attempt']} | {i['reason']} |" for i in summary["invalid"]]
    if summary["no_valid_run"]:
        lines += ["", "No valid run after all retries: " + ", ".join(summary["no_valid_run"])]
    lines += ["", "## Takeaway", "", "Written by the operator after reading the tables. It states plainly where the arms do not differ beyond their spread."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- main

def load_records(folder: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))] if folder.exists() else []


def write_summary(out: Path, tasks: list[dict], model: str, status: str) -> Path:
    records, attempts = load_records(out / "runs"), load_records(out / "attempts")
    path = out / "SUMMARY.draft.md"
    cli = records[0].get("cli", "agy") if records else "agy"
    path.write_text(summary_markdown(summarize(records, attempts), records, tasks, model, status, cli), encoding="utf-8")
    return path


def tokens_used(out: Path) -> int:
    return sum(r.get("total_tokens", 0) for r in [*load_records(out / "runs"), *load_records(out / "attempts")])


def plan_runs(tasks: list[dict], arms: list[str], reps: int, pilot: bool) -> list[tuple[dict, str, int]]:
    if pilot:
        return [(tasks[0], arm, 1) for arm in arms]
    return [(task, arm, rep) for rep in range(1, reps + 1) for task in tasks for arm in arms]


def full_run_blocker(confirmed: bool, pilot_out: Path | None, arms: list[str], model: str) -> str:
    """Why a full run may not start yet, or an empty string (FR-09, BEN-25)."""
    if not confirmed:
        return "full run needs --confirm-full after a valid pilot (FR-09)"
    if pilot_out is None:
        return "full run needs --pilot-out pointing at the pilot's output folder"
    pilot = load_records(pilot_out / "runs")
    if not pilot:
        return f"no pilot runs found in {pilot_out}"
    bad = [f"{r['case']}-{r['arm']}" for r in pilot if r.get("validity") != "valid"]
    if bad:
        return "pilot has runs that are not valid: " + ", ".join(bad)
    missing = [arm for arm in arms if not any(r["arm"] == arm and r.get("model") == model for r in pilot)]
    if missing:
        return f"pilot has no valid run with model {model} for arm(s): " + ", ".join(missing)
    return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--arms", default="A,B,C")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--cli", choices=sorted(DEFAULT_MODELS), default="codex", help="codex (sandboxed, FR-11) or agy")
    ap.add_argument("--model", default="", help="default: gemini-4-hydrogen-medium for agy, gpt-6-luna for codex")
    ap.add_argument("--effort", default="medium", help="reasoning effort for codex")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--budget", type=int, default=3_000_000, help="total-token budget for this output folder, across resumes")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--pilot", action="store_true", help="one case per arm (FR-09)")
    ap.add_argument("--confirm-full", action="store_true", help="operator confirmation for the full run (BEN-25)")
    ap.add_argument("--pilot-out", type=Path, help="output folder of the pilot; the full run needs a valid pilot run for every arm")
    ap.add_argument("--keep-clones", action="store_true")
    ap.add_argument("--summary-only", action="store_true")
    args = ap.parse_args(argv)
    args.model = args.model or DEFAULT_MODELS[args.cli]
    args.fixture = args.fixture.resolve()
    args.out = args.out.resolve()
    (args.out / "runs").mkdir(parents=True, exist_ok=True)

    if restore_key_lock(args.key):
        print("restored the answer key folder left locked by an interrupted run", file=sys.stderr)
    key = load_key(args.key)
    tasks = [t for t in key["tasks"] if not args.tasks or t["id"] in args.tasks.split(",")]
    arms = [a for a in args.arms.split(",") if a in ARMS]
    if args.summary_only:
        print(f"summary: {write_summary(args.out, tasks, args.model, 'draft')}")
        return 0
    if not args.pilot:
        problem = full_run_blocker(args.confirm_full, args.pilot_out, arms, args.model)
        if problem:
            print(problem, file=sys.stderr)
            return 2
    if args.cli == "codex":
        probe = Path(tempfile.mkdtemp(prefix="ctx-probe-"))
        try:
            problem = sandbox_node_problem(probe)
        finally:
            shutil.rmtree(probe, ignore_errors=True)
        if problem:
            print("STOP: " + problem, file=sys.stderr)
            return 3
    leaks = find_key_leaks(args.fixture, key["sentinel"], key["file_names"])
    if leaks:
        print("STOP: answer key reachable from the fixture:\n  " + "\n  ".join(leaks), file=sys.stderr)
        return 3

    status, code = "complete", 0
    with LockedKey(args.key):
        for task, arm, rep in plan_runs(tasks, arms, args.reps, args.pilot):
            stem = f"{task['id']}-{arm}-{rep}"
            record_path = args.out / "runs" / f"{stem}.json"
            if record_path.exists():
                continue
            stop = ""
            for attempt in range(args.retries + 1):
                used = tokens_used(args.out)
                if used >= args.budget:
                    stop, code = f"partial: token budget reached ({used} of {args.budget})", 4
                    break
                try:
                    record = run_one(task, arm, rep, args, key, f"{stem}-a{attempt}")
                except PreflightError as exc:
                    stop, code = f"stopped before {stem}: {exc}", 3
                    break
                record["attempt"] = attempt
                if record["validity"] == "quota":
                    stop, code = f"partial: paused on quota or rate limit at {stem}; rerun the same command to resume", 5
                    break
                if record["validity"] == "valid" or attempt == args.retries:
                    record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
                    break
                (args.out / "attempts").mkdir(exist_ok=True)
                (args.out / "attempts" / f"{stem}-a{attempt}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
            if stop:
                status = stop
                break
            print(f"{stem}: {record['validity']}{(' ' + record['invalid_reason']) if record.get('invalid_reason') else ''} "
                  f"calls_before_edit={record.get('calls_before_first_edit')} tokens={record.get('total_tokens')}")

    summary = write_summary(args.out, tasks, args.model, status)
    print(f"{status}; tokens used in this folder: {tokens_used(args.out)}; summary: {summary}", file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
