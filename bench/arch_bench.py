#!/usr/bin/env python3
"""Run and mechanically score the isolated architecture-generation benchmark."""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import glob
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

from context_bench import (
    CODEX_SANDBOX, LockedKey, PreflightError, agent_command, classify, cli_env,
    make_home, parse_codex_events, prepare_clone, processes_in,
    restore_key_lock, tool_leaks,
)

ROOT = Path(__file__).resolve().parents[1]
ARCH = Path("docs/architecture.md")
FRONTMATTER = {
    "id": r"project\.architecture",
    "type": r"architecture",
    "status": r"draft",
    "last_updated": r"\d{4}-\d{2}-\d{2}",
}
PLACEHOLDER = re.compile(r"<[^<>\n]+>|\{\{[^{}\n]+\}\}|\[TODO\]", re.I)
INLINE = re.compile(r"`([^`\n]+)`")
PATH = re.compile(r"(?:(?:\./|\.\./)?[\w.@-]+/)+[\w.@/-]+/?|[\w@.-]+\.[\w-]+")
COMMAND_TOOLS = {"npm", "pnpm", "yarn", "node", "npx", "make", "docker", "docker-compose",
                 "go", "dart", "flutter", "python", "python3", "uv", "just", "cargo", "bash", "sh"}
INSTRUCTION_FILES = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "GEMINI.md", "SKILL.md"}
ARCHIVE_EXCLUDES = tuple(
    f":(exclude,glob)**/{name}" for name in sorted(INSTRUCTION_FILES)
)


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, timeout=60)


def check_key_history(fixture: Path, key: Path) -> None:
    sentinel = json.loads(key.read_text())["sentinel"]
    if not sentinel:
        raise PreflightError("answer key needs a sentinel")
    content_matches = git(fixture, "log", "--all", "--root", "-m", "--full-history",
                          "--text", f"-S{sentinel}", "--format=%H")
    filename_matches = git(fixture, "log", "--all", "--full-history", "--format=%H",
                           "--", f":(glob)**/{key.name}")
    if content_matches or filename_matches:
        raise PreflightError(f"answer key appears in fixture history: {key.name}")


def command_verified(command: str, repo: Path) -> bool:
    try:
        tool, *args = shlex.split(command)
    except ValueError:
        return False
    if tool in {"npm", "pnpm", "yarn"}:
        manifest = repo / "package.json"
        if not manifest.is_file() or not args:
            return False
        if args[0] in {"install", "ci", "i"}:
            return args[0] != "ci" or (repo / "package-lock.json").is_file()
        if args[0] in {"run", "run-script"}:
            args = args[1:]
        return bool(args and args[0] in json.loads(manifest.read_text()).get("scripts", {}))
    if tool == "make":
        return any(
            file.is_file() and (not args or re.search(rf"^{re.escape(args[0])}\s*:", file.read_text(), re.M))
            for file in (repo / "Makefile", repo / "makefile", repo / "GNUmakefile")
        )
    if tool in {"node", "python", "python3", "bash", "sh"} and args:
        if not args[0].startswith("-"):
            return path_exists(repo, args[0])
        if tool == "node" and "--test" in args:
            scripts = [arg for arg in args if not arg.startswith("-")]
            return bool(scripts) and all(
                any(path_exists(repo, match) for match in glob.glob(arg, root_dir=repo, recursive=True))
                for arg in scripts
            )
    if tool == "docker-compose" or (tool == "docker" and args[:1] == ["compose"]):
        files = [args[index + 1] for index, arg in enumerate(args[:-1]) if arg in {"-f", "--file"}]
        return bool(files) and all(path_exists(repo, file) for file in files)
    return False


def path_exists(repo: Path, reference: str) -> bool:
    repo = repo.resolve()
    path = (repo / reference).resolve()
    return path.is_relative_to(repo) and path.exists()


def mechanical(repo: Path, template: str) -> dict:
    doc = (repo / ARCH).read_text()
    sections = re.findall(r"^## ([1-7]\. .+)$", template, re.M)
    missing_sections = [heading for heading in sections if not re.search(rf"^## {re.escape(heading)}\s*$", doc, re.M)]
    header = re.match(r"\A---\n(.+?)\n---\n", doc, re.S)
    invalid_fields = [key for key, pattern in FRONTMATTER.items()
                      if not header or not re.search(rf"^{key}:[ \t]*{pattern}[ \t]*(?:#.*)?$", header[1], re.M)]
    if "last_updated" not in invalid_fields:
        try:
            date.fromisoformat(re.search(r"^last_updated:[ \t]*(\d{4}-\d{2}-\d{2})", header[1], re.M)[1])
        except ValueError:
            invalid_fields.append("last_updated")
    # Ignore HTML comments and distinguish TypeScript generics from template placeholders.
    rendered = re.sub(r"<!--.*?-->", "", doc, flags=re.S)
    rendered = re.sub(r"(?<=\w)<[\w, |]+>(?!\w)", "", rendered)
    placeholders = PLACEHOLDER.findall(rendered)
    inline = set(INLINE.findall(doc))
    links = set(re.findall(r"\]\(([^\s)]+)\)", doc))
    commands = {entry for entry in inline if entry.split() and entry.split()[0] in COMMAND_TOOLS}
    for block in re.findall(r"^```(?:sh|shell|bash|zsh)\s*\n(.*?)^```", doc, re.M | re.S):
        commands.update(line.strip().removeprefix("$ ") for line in block.splitlines()
                        if line.strip() and not line.startswith("#"))
    tracked = git(repo, "ls-files", "-z").rstrip("\0").split("\0")
    file_names = {Path(path).name for path in tracked}
    suffixes = {Path(path).suffix for path in tracked}
    references = {
        entry for entry in inline if PATH.fullmatch(entry)
        and entry not in {"N/A", "n/a"} and not entry.startswith("@")
        and ("/" in entry or entry in file_names or Path(entry).suffix in suffixes)
    }
    for link in links:
        if link.startswith(("#", "/", "https://", "http://", "mailto:")):
            continue
        path = link.split("#", 1)[0]
        references.add(str(ARCH.parent / path))
    unverified = sorted(path for path in references if not path_exists(repo, path) and path not in file_names)
    unverified_commands = sorted(command for command in commands if not command_verified(command, repo))
    return {
        "sections_found": len(sections) - len(missing_sections),
        "sections_total": len(sections), "missing_sections": missing_sections,
        "frontmatter_found": len(FRONTMATTER) - len(invalid_fields),
        "frontmatter_total": len(FRONTMATTER), "invalid_frontmatter": invalid_fields,
        "placeholders": placeholders,
        "paths_verified": len(references) - len(unverified),
        "paths_total": len(references),
        "unverified_paths": unverified,
        "commands_verified": len(commands) - len(unverified_commands),
        "commands_total": len(commands),
        "unverified_commands": unverified_commands,
    }


def preflight(repo: Path, home: Path, key: Path, key_root: Path) -> None:
    if git(repo, "rev-list", "--all", "--count").strip() != "1" or git(repo, "remote").strip():
        raise PreflightError("fixture is not a single-commit repository without remotes")
    if os.path.lexists(repo / "docs") or any(
        path.name in INSTRUCTION_FILES
        or path.is_symlink() and not path.resolve().is_relative_to(repo)
        for path in repo.rglob("*") if not path.is_relative_to(repo / ".git")
    ):
        raise PreflightError("fixture still contains documentation, instructions, or an external symlink")
    for parent in repo.parents:
        if any((parent / name).exists() for name in ("AGENTS.md", "AGENTS.override.md")):
            raise PreflightError("operator instructions found in an ancestor of the clone")
    leaks = tool_leaks(home, repo, "codex")
    if leaks:
        raise PreflightError("unexpected tool configuration: " + "; ".join(leaks))
    probe = subprocess.run(
        ["codex", "sandbox", "-c", "sandbox_mode=workspace-write", *CODEX_SANDBOX[2:],
         "--", "/bin/sh", "-c", 'test -f package.json && test ! -r "$1" && test ! -x "$2"',
         "probe", str(key), str(key_root)],
        cwd=repo, env=cli_env(home, "codex"), capture_output=True, text=True, timeout=30,
    )
    if probe.returncode:
        raise PreflightError("sandbox or hidden-key isolation probe failed: " + probe.stderr.strip())


def run_attempt(args: argparse.Namespace, directory: Path, key: Path, key_root: Path,
                prompt: str, template: str) -> dict:
    with tempfile.TemporaryDirectory(prefix="spec-arch-", dir="/private/tmp") as scratch:
        root = Path(scratch)
        home = make_home(root, Path.home(), args.cli)
        repo = root / "repo"
        prepare_clone(args.fixture, "A", repo, exclude=ARCHIVE_EXCLUDES)
        with LockedKey(key_root):
            preflight(repo, home, key, key_root)
            started = datetime.now(timezone.utc)
            command = agent_command(args.cli, args, prompt, repo, home)
            command[2:2] = ["--ephemeral", "--ignore-rules", "-c", "approval_policy=never"]
            try:
                proc = subprocess.run(command, cwd=repo, env=cli_env(home, args.cli), stdin=subprocess.DEVNULL,
                                      text=True, capture_output=True, timeout=args.timeout)
                stdout, stderr, exit_code = proc.stdout, proc.stderr, proc.returncode
            except subprocess.TimeoutExpired as exc:
                stdout = (exc.stdout or b"").decode(errors="replace")
                stderr = (exc.stderr or b"").decode(errors="replace")
                exit_code = None
            ended = datetime.now(timezone.utc)
        (directory / "events.jsonl").write_text(stdout)
        (directory / "stderr.txt").write_text(stderr)
        metrics = parse_codex_events(stdout.splitlines(), str(repo), [str(Path.home()), str(key.parent)])
        validity, reason = classify(metrics, stderr, exit_code is None, processes_in(root))
        if validity == "valid" and exit_code != 0:
            validity, reason = "invalid", "nonzero-exit"
        record = {
            "suite": "1a-init-arch", "case": args.case, "arm": "faber-init-arch", "cli": args.cli,
            "home": str(home), "model": args.model, "effort": args.effort,
            "started_at": started.isoformat(), "ended_at": ended.isoformat(),
            "wall_seconds": (ended - started).total_seconds(), "exit_code": exit_code,
            "validity": validity, "invalid_reason": reason, **metrics,
        }
        if (repo / ARCH).is_file():
            output = directory / ARCH.name
            output.write_text((repo / ARCH).read_text())
            record["output_files"] = [str(output)]
            record["mechanical"] = mechanical(repo, template)
        else:
            record["output_files"] = []
        return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--key", required=True, type=Path, help="Private file under keys/<case>/")
    parser.add_argument("--out", required=True, type=Path, help="Private run directory outside either repository")
    parser.add_argument("--case", choices=("medium", "large"), required=True)
    parser.add_argument("--confirm-pilot", type=Path, help="Valid medium pilot record, with operator approval")
    parser.add_argument("--cli", choices=("codex",), default="codex")
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", default="low")
    parser.add_argument("--budget", required=True, type=int, help="Uncached token budget (input + output, excluding cache reads)")
    parser.add_argument("--timeout", type=int, default=420)
    args = parser.parse_args()
    if args.budget <= 0 or args.timeout <= 0:
        parser.error("budget and timeout must be positive")
    used = 0
    if args.case == "large":
        if not args.confirm_pilot:
            parser.error("large case requires a valid pilot and operator confirmation")
        pilot = json.loads(args.confirm_pilot.read_text())
        expected = {"suite": "1a-init-arch", "case": "medium", "validity": "valid",
                    "cli": args.cli, "model": args.model, "effort": args.effort}
        if any(pilot.get(name) != value for name, value in expected.items()):
            parser.error("pilot record does not match this run")
        used = pilot["tokens_used"]
        if used >= args.budget:
            print("Token budget reached; results are partial.")
            return
    key = args.key.resolve()
    key_root = key.parent.parent
    if key.parent.name != args.case or key_root.name != "keys":
        parser.error("store each key under keys/<case>/")
    for private_path in (key_root, args.out.resolve()):
        if any(private_path.is_relative_to(repo) for repo in (ROOT, args.fixture.resolve())):
            parser.error("keep keys and raw runs outside the repositories")
    restore_key_lock(key_root)
    check_key_history(args.fixture, key)
    skill = (ROOT / "skills/faber-init-arch/SKILL.md").read_text()
    rules = (ROOT / "rules/documentation-rules.md").read_text()
    template = (ROOT / "templates/architecture.md").read_text()
    prompt = (
        "Apply faber-init-arch to this repository in brownfield mode. Create docs/architecture.md. "
        "The complete skill and the files referenced by its Step 1 are supplied below. "
        "Use local repository paths for inspection.\n\n"
        f"## Skill\n{skill}\n## Documentation rules\n{rules}\n## Architecture template\n{template}"
    )
    args.out.mkdir(parents=True, mode=0o700, exist_ok=True)
    for attempt in range(1, 4):
        directory = args.out / f"attempt-{attempt}"
        directory.mkdir(mode=0o700)
        record = run_attempt(args, directory, key, key_root, prompt, template)
        used += record["total_tokens"]
        record["token_budget"] = args.budget
        record["tokens_used"] = used
        record["budget_reached"] = used >= args.budget
        (directory / "record.json").write_text(json.dumps(record, indent=2) + "\n")
        print(f"Attempt {attempt}: {record['validity']} ({used}/{args.budget} uncached tokens used)", flush=True)
        if used >= args.budget:
            print("Token budget reached; results are partial.", flush=True)
            return
        if record["validity"] != "invalid":
            return
    print("No valid run", flush=True)


if __name__ == "__main__":
    main()
