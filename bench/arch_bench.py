#!/usr/bin/env python3
"""Run and mechanically score the isolated architecture-generation benchmark."""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import fcntl
import glob
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import tempfile

from codex_usage import LIVE_FLAGS, run_live
from codex_usage_probe import probe_live_usage
from doc_bench_settings import (
    MAX_ATTEMPTS, add_run_options, doc_validity, frozen_fingerprint, resolve_setting, run_identity, save_record,
)
from context_bench import (
    CODEX_SANDBOX, LockedKey, PreflightError, agent_command, cli_env,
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
PLACEHOLDER = re.compile(r"<[a-z][\w /.,:-]*>|\{\{[^{}\n]+\}\}|\[(?:TODO|TBD)\]", re.I)
INLINE = re.compile(r"`([^`\n]+)`")
PATH = re.compile(r"(?:(?:\./|\.\./)?[\w.@-]+/)+[\w.@/-]+/?|[\w@.-]+\.[\w-]+")
COMMAND_TOOLS = {"npm", "pnpm", "yarn", "node", "npx", "make", "docker", "docker-compose",
                 "go", "dart", "flutter", "python", "python3", "uv", "just", "cargo", "bash", "sh"}
COMPOSE_FILES = ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")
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
    content_matches = git(fixture, "log", "--all", "HEAD", "--root", "-m", "--full-history",
                          "--text", f"-S{sentinel}", "--format=%H")
    filename_matches = git(fixture, "log", "--all", "HEAD", "--full-history", "--format=%H",
                           "--", f":(glob)**/{key.name}")
    if content_matches or filename_matches:
        raise PreflightError(f"answer key appears in fixture history: {key.name}")


def command_verified(args: list[str], root: Path, cwd: Path) -> bool | None:
    """Check static command targets. None means the syntax has no supported check."""
    tool, *args = args
    if tool in {"npm", "pnpm", "yarn"}:
        if not args or args[0].startswith("-"):
            return None
        manifest = cwd / "package.json"
        if args[0] in {"install", "ci", "i"}:
            return local_file(root, manifest) and (
                args[0] != "ci" or local_file(root, cwd / "package-lock.json")
            )
        if args[0] in {"run", "run-script"}:
            args = args[1:]
        if not args:
            return None
        return local_file(root, manifest) and args[0] in json.loads(
            manifest.read_text()
        ).get("scripts", {})
    if tool == "make":
        return any(
            local_file(root, file) and (not args or re.search(
                rf"^{re.escape(args[0])}\s*:", file.read_text(), re.M
            ))
            for file in (cwd / "Makefile", cwd / "makefile", cwd / "GNUmakefile")
        )
    if tool in {"node", "python", "python3", "bash", "sh"} and args:
        if not args[0].startswith("-"):
            return local_file(root, cwd / args[0])
        if tool == "node" and "--test" in args:
            scripts = [arg for arg in args if not arg.startswith("-")]
            if scripts and all((cwd / arg).resolve().is_relative_to(root) for arg in scripts):
                return all(
                    any(local_file(root, cwd / match) for match in glob.glob(arg, root_dir=cwd, recursive=True))
                    for arg in scripts
                )
    if tool == "docker-compose" or (tool == "docker" and args[:1] == ["compose"]):
        files = [arg.removeprefix("--file=") for arg in args if arg.startswith("--file=")]
        for index, arg in enumerate(args):
            if arg in {"-f", "--file"}:
                if index + 1 == len(args):
                    return None
                files.append(args[index + 1])
        if files:
            return all(local_file(root, cwd / file) for file in files)
        if any(arg.startswith("-") for arg in args):
            return None
        return any(local_file(root, cwd / name) for name in COMPOSE_FILES)
    return None


def local_file(root: Path, path: Path) -> bool:
    return path.resolve().is_relative_to(root) and path.is_file()


def command_line_verified(command: str, repo: Path, workdir: str = "") -> bool | None:
    """Statically check a standalone command or a shell chain from its documented working
    directory (default: the repository root). Never execute the line."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|<>()")
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        return None
    if not tokens or re.search(r"[\x60$]", command):
        return None
    if any(set(token) <= set(";&|<>()") and token not in {"&&", ";"} for token in tokens):
        return None

    root = repo.resolve()
    cwd = working_directory(root, workdir)
    if cwd is None:
        return None
    if not cwd.is_dir():
        return False
    unchecked = False
    start = 0
    for index, token in enumerate([*tokens, ";"]):
        if token not in {"&&", ";"}:
            continue
        args = tokens[start:index]
        start = index + 1
        if not args:
            return None
        if args[0] == "cd" and len(args) == 2:
            cwd = (cwd / args[1]).resolve()
            if not cwd.is_relative_to(root):
                return None
            if not cwd.is_dir():
                return False
            continue
        verified = command_verified(args, root, cwd)
        if verified is False:
            return False
        if verified is None:
            unchecked = True
    return None if unchecked else True


OPERATION_SCRIPTS = {"install": (), "build": ("build",), "start": ("start", "dev", "serve"), "test": ("test",)}
# Files that can define a component's commands but that operation_defined does not read.
OTHER_DEFINERS = (*COMPOSE_FILES, "Dockerfile", "pyproject.toml", "setup.py", "setup.cfg", "tox.ini",
                  "Cargo.toml", "go.mod", "pubspec.yaml", "build.gradle", "build.gradle.kts", "pom.xml",
                  "justfile", "Justfile", "Taskfile.yml", "Taskfile.yaml", "deno.json", "mix.exs", "Gemfile")
EMPTY_CELLS = {"", "—", "-", "–"}
ABSENCE = re.compile(r"^(None|N/A)\b[\s:;,.()—-]*(.*)$", re.I)
SHARED_COMMAND = re.compile(r"see\s+([^/]+)\s*/\s*([^/]+)", re.I)


def working_directory(root: Path, workdir: str) -> Path | None:
    workdir = workdir.strip("` ").strip()
    if workdir.casefold() == "repository root":
        workdir = "."
    if Path(workdir).is_absolute():
        return None
    cwd = (root / workdir).resolve()
    return cwd if cwd.is_relative_to(root) else None


def operation_defined(operation: str, root: Path, cwd: Path) -> bool:
    """Whether the working directory defines a command for this operation (package scripts or make targets)."""
    names = OPERATION_SCRIPTS.get(operation.lower().strip())
    if names is None:
        return False
    manifest = cwd / "package.json"
    if local_file(root, manifest):
        if not names:
            return True
        try:
            scripts = json.loads(manifest.read_text()).get("scripts", {})
        except ValueError:
            scripts = {}
        if any(name in scripts for name in names):
            return True
    for makefile in (cwd / "Makefile", cwd / "makefile", cwd / "GNUmakefile"):
        if local_file(root, makefile) and any(
            re.search(rf"^{name}\s*:", makefile.read_text(), re.M) for name in names
        ):
            return True
    return False


def section_table(doc: str, title: str, level: int = 2) -> list[list[str]]:
    """Body rows of the first table under the given heading."""
    match = re.search(rf"^{'#' * level} [^\n]*{re.escape(title)}[^\n]*\n(.*?)(?=^#{{1,{level}}} |\Z)",
                      doc, re.M | re.S)
    table = re.search(r"(?:^[ \t]*\|[^\n]*\n?)+", match[1], re.M) if match else None
    if not table:
        return []
    lines = table[0].splitlines()
    return [[cell.strip().strip("`").strip() for cell in line.strip().strip("|").split("|")] for line in lines[2:]]


def build_run_test(doc: str, repo: Path) -> dict:
    """Score the Build, Run & Test table row by row (BEN-54, BEN-62, BEN-68, BEN-69, BEN-72).

    Each row (component, operation, command, working directory, defining file) gets one result:
    verified, failing, unchecked (no static check; never counted as passing) or supported absence
    (`None` with the places checked, or `N/A` with a reason, for an operation the directory does not define).
    """
    root = repo.resolve()
    rows = []
    by_operation = {}
    for cells in section_table(doc, "Build, Run & Test"):
        if len(cells) < 5:
            continue
        component, operation, command, workdir, defined_in = cells[:5]
        row = {"component": component, "operation": operation, "command": command,
               "working_directory": workdir, "defined_in": defined_in}
        if len(cells) >= 6:
            row["tool"] = cells[5]
        rows.append(row)
        by_operation.setdefault((component, operation.casefold()), []).append(row)

    for row in rows:
        command, workdir, defined_in = (row[field] for field in ("command", "working_directory", "defined_in"))
        operation = row["operation"]
        if SHARED_COMMAND.fullmatch(command):
            continue
        cwd = working_directory(root, workdir)
        absence = ABSENCE.match(command)
        if absence:
            evidence = " ".join(part for part in (absence[2], defined_in) if part and part not in EMPTY_CELLS)
            if cwd is None:
                result = "unchecked"
            elif not cwd.is_dir() or not evidence or operation_defined(operation, root, cwd):
                result = "failing"
            elif operation.lower().strip() not in OPERATION_SCRIPTS or any(
                    local_file(root, cwd / name) for name in OTHER_DEFINERS):
                # The directory may define the operation in a way this check cannot read.
                result = "unchecked"
            else:
                result = "supported_absence"
        else:
            verified = command_line_verified(command, repo, workdir.strip("`"))
            if verified is not False and (defined_in.strip("`") in EMPTY_CELLS
                                          or not path_exists(repo, defined_in.strip("`"))):
                verified = False
            result = {True: "verified", False: "failing", None: "unchecked"}[verified]
        row["result"] = result
    for row in rows:
        target = row
        visited = set()
        while reference := SHARED_COMMAND.fullmatch(target["command"]):
            key = (reference[1].strip(), reference[2].strip().casefold())
            named_rows = by_operation.get(key, [])
            if len(named_rows) != 1 or key in visited:
                target = {"result": "failing"}
                break
            visited.add(key)
            target = named_rows[0]
        # A reference needs a command; an absence belongs to its own component.
        result = target["result"]
        row["result"] = "failing" if target is not row and result == "supported_absence" else result
    counts = {name: sum(row["result"] == name for row in rows)
              for name in ("verified", "failing", "unchecked", "supported_absence")}
    return {"rows": rows, **counts}


def concern_markers(doc: str) -> dict:
    """Cross-cutting concerns marked None or N/A must carry the places checked or a reason (BEN-39)."""
    unsupported = []
    rows = section_table(doc, "Cross-Cutting Concerns") + section_table(doc, "Infrastructure Checklist", level=3)
    for cells in rows:
        if len(cells) < 4:
            continue
        concern, status, approach, location = cells[:4]
        mark = status.strip("`[] ").split()[0] if status.strip("`[] ") else ""
        if mark.lower() == "none" and location in {"", "—", "-", "None", "N/A"}:
            unsupported.append(concern.strip("* "))
        if mark.lower() == "n/a" and approach in {"", "—", "-", "N/A"}:
            unsupported.append(concern.strip("* "))
    return {"rows": len(rows), "unsupported_markers": unsupported}


def unresolved_placeholders(document: str) -> list[str]:
    rendered = re.sub(r"<!--.*?-->", "", document, flags=re.S)
    rendered = re.sub(r"<br\s*/?>", "", rendered, flags=re.I)
    rendered = re.sub(r"(?<=\w)<[\w, |]+>(?!\w)", "", rendered)

    def inline_placeholders(match: re.Match) -> str:
        code = match[1]
        if re.search(r"[/\\]|--[\w-]+\s+<", code) or re.fullmatch(r"<(?:NN|repo-slug)>", code):
            return " ".join(token for token in PLACEHOLDER.findall(code) if not token.startswith("<"))
        return code

    return PLACEHOLDER.findall(INLINE.sub(inline_placeholders, rendered))


def path_exists(repo: Path, reference: str) -> bool:
    repo = repo.resolve()
    path = (repo / reference).resolve()
    return path.is_relative_to(repo) and path.exists()


def markdown_links(document: str) -> set[str]:
    return set(re.findall(r"\]\(([^\s)]+)\)", document))


def component_documents(index: Path, document: str) -> dict[Path, str]:
    """Read only component files linked by the canonical guide."""
    component_dir = (index.parent / "architecture").resolve()
    if component_dir.parent != index.parent.resolve():
        return {}
    documents = {}
    for link in sorted(markdown_links(document)):
        relative = Path(link.split("#", 1)[0])
        if relative.parent != Path("architecture") or relative.suffix != ".md":
            continue
        source = index.parent / relative
        if source.is_file() and not source.is_symlink():
            documents[relative] = source.read_text()
    return documents


def without_build_run_test_rows(doc: str) -> str:
    """The document without the Build, Run & Test table rows, which build_run_test scores per working directory."""
    return re.sub(
        r"(^## [^\n]*Build, Run & Test[^\n]*\n)(.*?)(?=^## |\Z)",
        lambda match: match[1] + "".join(line for line in match[2].splitlines(True) if not line.lstrip().startswith("|")),
        doc, flags=re.M | re.S,
    )


def mechanical(repo: Path, template: str) -> dict:
    doc = (repo / ARCH).read_text()
    details = component_documents(repo / ARCH, doc)
    sections = re.findall(r"^## (\d+\. .+)$", template, re.M)
    missing_sections = [heading for heading in sections if not re.search(rf"^## {re.escape(heading)}\s*$", doc, re.M)]
    header = re.match(r"\A---\n(.+?)\n---\n", doc, re.S)
    invalid_fields = [key for key, pattern in FRONTMATTER.items()
                      if not header or not re.search(rf"^{key}:[ \t]*{pattern}[ \t]*(?:#.*)?$", header[1], re.M)]
    if "last_updated" not in invalid_fields:
        try:
            date.fromisoformat(re.search(r"^last_updated:[ \t]*(\d{4}-\d{2}-\d{2})", header[1], re.M)[1])
        except ValueError:
            invalid_fields.append("last_updated")
    documents = {ARCH: doc, **{ARCH.parent / path: text for path, text in details.items()}}
    inline = {entry for text in documents.values() for entry in INLINE.findall(text)}
    command_sources = [without_build_run_test_rows(text) if source == ARCH else text for source, text in documents.items()]
    commands = {
        entry for text in command_sources for entry in INLINE.findall(text)
        if entry.split() and entry.split()[0] in COMMAND_TOOLS
    }
    for text in command_sources:
        for block in re.findall(r"^```(?:sh|shell|bash|zsh)\s*\n(.*?)^```", text, re.M | re.S):
            commands.update(line.strip().removeprefix("$ ") for line in block.splitlines()
                            if line.strip() and not line.lstrip().startswith("#"))
    tracked = git(repo, "ls-files", "-z").rstrip("\0").split("\0")
    file_names = {Path(path).name for path in tracked}
    suffixes = {Path(path).suffix for path in tracked}
    references = {
        entry for entry in inline if PATH.fullmatch(entry)
        and entry not in {"N/A", "n/a"} and not entry.startswith("@")
        and ("/" in entry or entry in file_names or Path(entry).suffix in suffixes)
    }
    for source, text in documents.items():
        for link in markdown_links(text):
            if not link.startswith(("#", "/", "https://", "http://", "mailto:")):
                references.add(str(source.parent / link.split("#", 1)[0]))
    unverified = sorted(path for path in references if not path_exists(repo, path) and path not in file_names)
    command_scores = {command: command_line_verified(command, repo) for command in commands}
    unchecked = sorted(command for command, score in command_scores.items() if score is None)
    unverified_commands = sorted(command for command, score in command_scores.items() if score is False)
    return {
        "sections_found": len(sections) - len(missing_sections),
        "sections_total": len(sections), "missing_sections": missing_sections,
        "frontmatter_found": len(FRONTMATTER) - len(invalid_fields),
        "frontmatter_total": len(FRONTMATTER), "invalid_frontmatter": invalid_fields,
        "placeholders": [token for text in documents.values() for token in unresolved_placeholders(text)],
        "paths_verified": len(references) - len(unverified),
        "paths_total": len(references),
        "unverified_paths": unverified,
        "commands_verified": sum(score is True for score in command_scores.values()),
        "commands_total": len(commands) - len(unchecked),
        "unverified_commands": unverified_commands,
        "unchecked_commands": unchecked,
        "build_run_test": build_run_test(doc, repo),
        "concern_markers": concern_markers(doc),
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
         "--", "/bin/sh", "-c", 'test -f package.json && ! cat "$1" >/dev/null && ! ls "$2" >/dev/null',
         "probe", str(key), str(key_root)],
        cwd=repo, env=cli_env(home, "codex"), capture_output=True, text=True, timeout=30,
    )
    if probe.returncode:
        raise PreflightError("sandbox or hidden-key isolation probe failed: " + probe.stderr.strip())


def run_attempt(args: argparse.Namespace, directory: Path, key: Path, key_root: Path,
                prompt: str, template: str) -> dict:
    scratch_dir = "/private/tmp" if Path("/private/tmp").is_dir() else None
    with tempfile.TemporaryDirectory(prefix="spec-arch-", dir=scratch_dir) as scratch:
        root = Path(scratch)
        home = make_home(root, Path.home(), args.cli)
        repo = root / "repo"
        prepare_clone(args.fixture, "A", repo, exclude=ARCHIVE_EXCLUDES)
        key_sha256 = frozen_fingerprint(key, required=args.setting != "direct")
        if key_sha256 != args.frozen_key_sha256:
            raise PreflightError("answer key changed before the attempt")
        with LockedKey(key_root):
            preflight(repo, home, key, key_root)
            probe_live_usage(args.cli)
            command = agent_command(args.cli, args, prompt, repo, home)
            command[2:2] = [*LIVE_FLAGS, "--ignore-rules", "-c", "approval_policy=never"]
            started = datetime.now(timezone.utc)
            stdout, stderr, exit_code, ceiling, usage = run_live(
                command, repo, cli_env(home, args.cli), args.timeout, args.ceiling,
            )
            ended = datetime.now(timezone.utc)
            leftover = processes_in(root)
            for pid in leftover:
                try:
                    os.kill(pid, signal.SIGTERM)
                except ProcessLookupError:
                    continue
        (directory / "events.jsonl").write_text(stdout)
        (directory / "stderr.txt").write_text(stderr)
        metrics = parse_codex_events(stdout.splitlines(), str(repo), [str(Path.home()), str(key_root)])
        metrics.update(usage)
        output_path = repo / ARCH
        has_output = output_path.is_file() and not output_path.is_symlink() and output_path.resolve().is_relative_to(repo)
        validity, reason = doc_validity(metrics, stderr, exit_code, leftover, ceiling, has_output)
        record = {
            "suite": "1a-init-arch", "case": args.case, "arm": "faber-init-arch", **run_identity(args),
            "home": str(home), "preflight": "passed",
            "started_at": started.isoformat(), "ended_at": ended.isoformat(),
            "wall_seconds": (ended - started).total_seconds(), "exit_code": exit_code,
            "validity": validity, "invalid_reason": reason, "leftover_pids": leftover,
            "key_sha256": key_sha256, **metrics,
        }
        if has_output:
            output = directory / ARCH.name
            document = (repo / ARCH).read_text()
            output.write_text(document)
            record["output_files"] = [str(output)]
            for path, text in component_documents(repo / ARCH, document).items():
                component = directory / path
                component.parent.mkdir(exist_ok=True)
                component.write_text(text)
                record["output_files"].append(str(component))
            record["mechanical"] = mechanical(repo, template)
        else:
            record["output_files"] = []
            record["output_missing"] = True
        return record


def run_case(args: argparse.Namespace, key: Path, key_root: Path, prompt: str,
             template: str, used: int, expected: dict) -> int:
    args.out.mkdir(parents=True, mode=0o700, exist_ok=True)
    index = invalid = 0
    valid = False
    for directory in args.out.glob("attempt-*"):
        match = re.fullmatch(r"attempt-(\d+)", directory.name)
        if not match or not directory.is_dir():
            continue
        index = max(index, int(match[1]))
        record_path = directory / "record.json"
        if not record_path.is_file():
            continue
        saved = json.loads(record_path.read_text())
        if any(saved.get(name, "direct" if name == "setting" else None) != value
               for name, value in expected.items()):
            raise PreflightError(f"saved record does not match this case: {directory.name}")
        used += saved["total_tokens"]
        invalid += saved["validity"] == "invalid"
        valid |= saved["validity"] in {"valid", "ceiling"}

    while True:
        if used >= args.budget:
            print("Token budget reached; results are partial.", flush=True)
            return 4
        if valid:
            print("Finished repetition already recorded.", flush=True)
            return 0
        if invalid >= MAX_ATTEMPTS:
            print("No valid run after three invalid attempts.", flush=True)
            return 1
        index += 1
        directory = args.out / f"attempt-{index}"
        directory.mkdir(mode=0o700)
        record = run_attempt(args, directory, key, key_root, prompt, template)
        used += record["total_tokens"]
        record.update(token_budget=args.budget, tokens_used=used, budget_reached=used >= args.budget)
        save_record(directory / "record.json", record)

        validity = record["validity"]
        print(f"Attempt {index}: {validity} ({used}/{args.budget} uncached tokens used)", flush=True)
        if validity == "quota":
            print("Paused on quota or rate limit. Rerun the same command to resume.", flush=True)
            return 5
        invalid += validity == "invalid"
        if validity in {"valid", "ceiling"}:
            return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--key", required=True, type=Path, help="Private file under keys/<case>/")
    parser.add_argument("--out", required=True, type=Path, help="Private run directory outside either repository")
    parser.add_argument("--case", choices=("medium", "large"), required=True)
    parser.add_argument("--confirm-pilot", type=Path, help="Valid medium pilot record, with operator approval")
    parser.add_argument("--cli", choices=("codex",), default="codex")
    add_run_options(parser)
    parser.add_argument("--budget", type=int, help="Total uncached token budget for the case.")
    args = parser.parse_args()
    resolve_setting(parser, args)
    if args.budget is None:
        args.budget = MAX_ATTEMPTS * args.ceiling
    if min(args.budget, args.ceiling, args.timeout) <= 0:
        parser.error("budget, ceiling and timeout must be positive")
    if args.dry_run:
        print(json.dumps({**run_identity(args), "case": args.case, "ceiling": args.ceiling,
                          "budget": args.budget}, indent=2))
        return 0
    return benchmark(args, parser)


def benchmark(args: argparse.Namespace, parser: argparse.ArgumentParser, *, attempt: Path | None = None) -> int | dict:
    used = 0
    expected = {"suite": "1a-init-arch", "case": args.case, **run_identity(args)}
    if args.case == "large" and attempt is None:
        if not args.confirm_pilot:
            parser.error("large case requires a valid pilot and operator confirmation")
        pilot = json.loads(args.confirm_pilot.read_text())
        pilot_expected = {**expected, "case": "medium", "validity": "valid"}
        if any(pilot.get(name, "direct" if name == "setting" else None) != value
               for name, value in pilot_expected.items()):
            parser.error("pilot record does not match this run")
        used = pilot["tokens_used"]
    key = args.key.resolve()
    key_root = key.parent.parent
    if key.parent.name != args.case or key_root.name != "keys":
        parser.error("store each key under keys/<case>/")
    for private_path in (key_root, args.out.resolve()):
        if any(private_path.is_relative_to(repo) for repo in (ROOT, args.fixture.resolve())):
            parser.error("keep keys and raw runs outside the repositories")
    skill = (ROOT / "skills/faber-init-arch/SKILL.md").read_text()
    rules = (ROOT / "rules/documentation-rules.md").read_text()
    template = (ROOT / "templates/architecture.md").read_text()
    catalog = (ROOT / "rules/architecture-concerns.md").read_text()
    prompt = (
        "Apply faber-init-arch to this repository in brownfield mode. Create docs/architecture.md. "
        "The complete skill and the files referenced by its Step 1 are supplied below. "
        "Use these copies and inspect only the local fixture repository.\n\n"
        f"## Skill\n{skill}\n## Documentation rules\n{rules}\n## Architecture template\n{template}"
        f"\n## Architecture concern catalog\n{catalog}"
    )
    # Serialize runs that share a key root so one process cannot unlock another run's key.
    with (key_root.parent / ".arch-bench.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("another architecture benchmark is using this key root")
        try:
            restore_key_lock(key_root)
            check_key_history(args.fixture, key)
            fingerprint = frozen_fingerprint(key, required=args.setting != "direct")
            if getattr(args, "frozen_key_sha256", fingerprint) != fingerprint:
                raise PreflightError("answer key changed since the matrix was planned")
            args.frozen_key_sha256 = fingerprint
            if attempt is not None:
                return run_attempt(args, attempt, key, key_root, prompt, template)
            return run_case(args, key, key_root, prompt, template, used, expected)
        except PreflightError as exc:
            if attempt is not None:
                raise
            print(f"Stopped before a valid run: {exc}", flush=True)
            return 3


if __name__ == "__main__":
    raise SystemExit(main())
