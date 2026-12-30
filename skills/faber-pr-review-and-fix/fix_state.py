"""Persist fix-loop checkpoints and reserve budgeted reviewer attempts."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile


DISCUSS = Path(__file__).resolve().parent.parent / "faber-discuss"
sys.path.insert(0, str(DISCUSS))
from discuss_log import redact_text  # noqa: E402
from discuss_round import RUNNER_TIMEOUT  # noqa: E402
from ledger_safety import LedgerError, require_owner, secure_existing, write_record  # noqa: E402


CHECKPOINT = "fix-checkpoint.json"
STAGES = {"review", "debate", "pre-fix", "patch", "verify", "worth", "complete"}
WORTH_SNAPSHOT = "worth-snapshot-tree"
ARTIFACT = re.compile(r"(?:(?:worth-)?snapshot-tree|worth-batch\.diff|pre-existing-untracked\.txt|fix-(?:cycle|cumulative)-[1-9]\d*\.diff)")
ATTEMPT = re.compile(r"(p[123]-r([1-9]\d*))-")
IDENTITY = ("repository", "target", "base", "target_head", "options")


def read_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path.name}")
    return value


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        pending = Path(output.name)
        try:
            output.write((json.dumps(value, indent=2) + "\n").encode())
            output.close()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def git(repo, *args, env=None):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        capture_output=True, check=True, timeout=60, env=env,
    )
    return result.stdout


def visible_paths(repo, ledger):
    paths = ["--", "."]
    if repo in ledger.parents:
        paths.append(f":(top,exclude,literal){ledger.relative_to(repo).as_posix()}")
    return paths


def changed_since_batch_snapshot(repo, ledger, state):
    """Paths that differ from the snapshot taken before the WORTH batch; the real index is not touched."""
    if WORTH_SNAPSHOT not in state["artifacts"]:
        return []
    paths = visible_paths(repo, ledger)
    with tempfile.TemporaryDirectory() as folder:
        index = Path(folder) / "index"
        index.write_bytes((repo / os.fsdecode(git(repo, "rev-parse", "--git-path", "index").rstrip(b"\n"))).read_bytes())
        env = {**os.environ, "GIT_INDEX_FILE": str(index)}
        git(repo, "-c", "core.safecrlf=false", "add", "-A", *paths, env=env)
        current = git(repo, "write-tree", env=env).decode().strip()
    before = (ledger / WORTH_SNAPSHOT).read_text().strip()
    names = git(repo, "diff", "--name-only", "--no-renames", "-z", before, current, *paths)
    return [os.fsdecode(name) for name in names.split(b"\0") if name]


def fingerprint(repo, ledger):
    """Capture staged, unstaged and visible untracked state without altering Git."""
    root = os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\n"))
    if Path(root).resolve() != repo:
        raise ValueError("The saved repository must be the worktree root.")
    if repo == ledger:
        raise ValueError("The ledger must be separate from the worktree root.")
    paths = visible_paths(repo, ledger)

    digest = hashlib.sha256()

    def include(value):
        digest.update(len(value).to_bytes(8, "big"))
        digest.update(value)

    status = git(repo, "status", "--porcelain=v2", "-z", "--ignore-submodules=none", *paths)
    for row in status.split(b"\0"):
        fields = row.split(b" ", 3)
        if len(fields) == 4 and fields[0] in (b"1", b"2", b"u"):
            submodule = fields[2]
            if submodule.startswith(b"S") and submodule[2:] != b"..":
                raise ValueError("Cannot checkpoint a submodule with local changes.")
    include(status)
    for flags in ((), ("--cached",)):
        include(git(repo, "diff", *flags, "--binary", "--no-ext-diff", "--no-textconv", "HEAD", *paths))
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "-z", *paths)
    for raw_path in sorted(filter(None, untracked.split(b"\0"))):
        path = repo / os.fsdecode(raw_path)
        mode = path.lstat().st_mode
        include(raw_path)
        include(str(mode).encode())
        if stat.S_ISLNK(mode):
            include(os.fsencode(os.readlink(path)))
        elif stat.S_ISREG(mode):
            content_hash = hashlib.sha256()
            with path.open("rb") as contents:
                for chunk in iter(lambda: contents.read(64 * 1024), b""):
                    content_hash.update(chunk)
            include(content_hash.digest())
        else:
            raise ValueError(f"Cannot checkpoint untracked path {os.fsdecode(raw_path)}.")
    return {
        "local_head": git(repo, "rev-parse", "HEAD").decode().strip(),
        "worktree": digest.hexdigest(),
    }


def artifacts(ledger, names):
    result = {}
    for name in names:
        if not ARTIFACT.fullmatch(name):
            raise ValueError(f"Invalid checkpoint artifact: {name}")
        path = ledger / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or invalid checkpoint artifact: {name}")
        contents = path.read_bytes()
        if redact_text(contents.decode(errors="replace"))[1]:
            raise ValueError(f"{name} contains text that requires redaction; cannot save an exact checkpoint.")
        result[name] = hashlib.sha256(contents).hexdigest()
    return result


def verify_artifacts(ledger, state):
    if artifacts(ledger, state["artifacts"]) != state["artifacts"]:
        raise ValueError("A saved baseline or fix diff changed. Start from a new reviewed baseline.")


def saved_budget(options):
    budget = options["budget"]
    if type(budget) is not int or budget < 0:
        raise ValueError("Invalid saved token allowance.")
    return budget


def save(ledger, draft):
    if draft["stage"] not in STAGES:
        raise ValueError("Invalid checkpoint stage.")
    target = ledger / CHECKPOINT
    repo = Path(draft["repository"]).resolve()
    draft = {**draft, "repository": str(repo)}
    state = {key: draft[key] for key in (*IDENTITY, "stage", "progress")}
    saved_budget(state["options"])
    if redact_text(json.dumps(state, indent=2))[1]:
        raise ValueError("Checkpoint data requires redaction; remove the sensitive values before saving.")
    cycle = state["progress"]["cycle"]
    if type(cycle) is not int or cycle < 0:
        raise ValueError("Invalid fix cycle.")
    state["artifacts"] = artifacts(ledger, draft.get("artifacts", []))
    if state["stage"] == "verify":
        required = {"snapshot-tree", f"fix-cycle-{cycle}.diff", f"fix-cumulative-{cycle}.diff"}
        if not required.issubset(state["artifacts"]):
            raise ValueError("Verification requires the original baseline and both saved fix diffs.")
    state.update(fingerprint(repo, ledger))
    if target.exists():
        previous = read_json(target)
        if previous.get("version") != 1 or previous.get("stage") == "complete":
            raise ValueError("Cannot update an unsupported or completed checkpoint.")
        verify_artifacts(ledger, previous)
        if any(state[key] != previous[key] for key in (*IDENTITY, "local_head")):
            raise ValueError("The saved target, head or run options changed.")
        recorded_patch = (
            (previous["stage"], state["stage"]) == ("patch", "verify")
            and previous["progress"]["cycle"] == cycle
        ) or (previous["stage"], state["stage"]) == ("worth", "complete")
        if state["worktree"] != previous["worktree"] and not recorded_patch:
            raise ValueError("The working tree changed outside a recorded patch. Start from a new reviewed baseline.")
        for name in ("snapshot-tree", "pre-existing-untracked.txt"):
            if name in previous["artifacts"] and name not in state["artifacts"]:
                raise ValueError("Keep the original pre-fix baseline in the checkpoint.")
    state["version"] = 1
    atomic_json(target, state)
    return state


def resume(ledger, target_head):
    state = read_json(ledger / CHECKPOINT)
    if state.get("version") != 1 or state.get("stage") not in STAGES:
        raise ValueError("Unsupported fix checkpoint.")
    if state["stage"] == "complete":
        raise ValueError("The fix run has already ended.")
    if state["stage"] == "worth":
        # An interrupted WORTH offer or batch is reported, never resumed (feature 05 FR-09).
        verify_artifacts(ledger, state)
        changed = changed_since_batch_snapshot(Path(state["repository"]), ledger, state)
        return {**state, "interrupted_batch": True, "changed_files": changed}
    if state["target_head"] != target_head:
        raise ValueError("The target head changed. Start from a new reviewed baseline.")
    verify_artifacts(ledger, state)
    current = fingerprint(Path(state["repository"]), ledger)
    if any(state[key] != value for key, value in current.items()):
        raise ValueError("The local head or working tree changed. Start from a new reviewed baseline.")
    return state


def measured_usage(ledger, tag, round_row):
    reply_path = ledger / f"{tag}-reply.json"
    try:
        reply = read_json(reply_path)
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
        # Interruption may leave a partial reply. A completed round or the reservation still counts.
        reply = {}
    usage = (round_row or reply).get("usage") or {}
    total = usage.get("total_tokens")
    if type(total) is not int or total < 0:
        return None
    if total or usage.get("cache_read_tokens"):
        return total
    provider = (reply.get("raw_provider") or {}).get("usage") or {}
    return total if provider else None


def attempt_usage(ledger, paths):
    rows_path = ledger / "rounds.jsonl"
    rows = []
    if rows_path.exists():
        rows = [json.loads(line) for line in rows_path.read_text().split("\n") if line.strip()]
    rounds = {row["tag"]: row for row in rows}
    reservations = {
        path.name.removesuffix("-attempt.json"): read_json(path)
        for path in paths if ATTEMPT.match(path.name) and path.name.endswith("-attempt.json")
    }
    attempts = set(reservations) | set(rounds)
    measured = reserved = 0
    unknown = []
    for tag in sorted(attempts):
        usage = measured_usage(ledger, tag, rounds.get(tag))
        if usage is not None:
            measured += usage
            continue
        charge = reservations.get(tag, {}).get("estimate")
        if type(charge) is not int or charge <= 0:
            raise ValueError(f"Usage for {tag} is unknown and no estimate was saved.")
        reserved += charge
        unknown.append(tag)
    return {"measured": measured, "reserved_unknown": reserved, "unknown": unknown}, attempts


def reserve_attempt(ledger, phase, estimate, budget):
    if estimate <= 0:
        raise ValueError("No usable estimate for the next reviewer attempt.")
    paths = list(ledger.iterdir())
    usage, attempts = attempt_usage(ledger, paths)
    print(json.dumps({**usage, "next_estimate": estimate, "budget": budget}), flush=True)
    if usage["measured"] + usage["reserved_unknown"] + estimate > budget:
        return None
    used = {
        int(match[2]) for path in paths
        if (match := ATTEMPT.match(path.name)) and match[1].startswith(f"p{phase}-")
    }
    used.update(int(tag.split("-r")[1]) for tag in attempts if tag.startswith(f"p{phase}-r"))
    tag = f"p{phase}-r{max(used, default=0) + 1}"
    # Exclusive creation is the reservation. A partial record fails closed on retry.
    write_record(ledger / f"{tag}-attempt.json", json.dumps({"estimate": estimate}).encode("utf-8"), exclusive=True)
    return tag


def launch(args, ledger):
    state = resume(ledger, args.target_head)
    if state["stage"] != {1: "review", 2: "debate", 3: "verify"}[args.phase]:
        raise ValueError("Reviewer phase does not match the checkpoint stage.")
    options = state["options"]
    if options["engine_mode"] != "cross-model" or state["progress"].get("standalone_after_failure"):
        raise ValueError("This run uses standalone review.")
    runner = DISCUSS / "discuss_round.py"
    prompt = Path(args.prompt).read_bytes()
    if redact_text(prompt.decode(errors="replace"))[1]:
        raise ValueError("Reviewer packet still contains text that requires redaction.")
    tag = reserve_attempt(ledger, args.phase, args.estimate, saved_budget(options))
    if tag is None:
        return 10
    write_record(ledger / f"{tag}-prompt.md", prompt, exclusive=True)
    print(f"Reviewer attempt: {tag}", flush=True)
    command = [sys.executable, str(runner), str(ledger), tag, "--cli", options["cli"],
               "--model", options["model"], "--cwd", args.review_root, "--add-dir", str(ledger), "--caller", "fix"]
    if args.conversation:
        command.extend(["--conversation", args.conversation])
    if args.run:
        command.extend(["--run", args.run])
    if args.phase == 3:
        command.extend(["--verdicts", "APPROVE,REQUEST_CHANGES,NEEDS_DECISION"])
    elif args.phase == 1:  # A review turn; the verdict comes from the record.
        command.extend(["--verdicts", "DONE"])
    if options.get("test"):
        command.append("--test")
        if options["cli"] in ("codex", "claude"):
            command.extend(["--effort", "low"])
    return subprocess.run(command, check=False, timeout=RUNNER_TIMEOUT).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save_parser = commands.add_parser("save")
    save_parser.add_argument("ledger")
    save_parser.add_argument("draft")
    resume_parser = commands.add_parser("resume")
    resume_parser.add_argument("ledger")
    resume_parser.add_argument("target_head")
    usage_parser = commands.add_parser("usage")
    usage_parser.add_argument("ledger")
    attempt = commands.add_parser("attempt")
    attempt.add_argument("ledger")
    attempt.add_argument("target_head")
    attempt.add_argument("phase", type=int, choices=(1, 2, 3))
    attempt.add_argument("prompt")
    attempt.add_argument("estimate", type=int)
    attempt.add_argument("review_root")
    attempt.add_argument("--conversation", default="")
    for command in commands.choices.values():
        command.add_argument("--run", help="the run ID of this run; needed after a continuation")
    args = parser.parse_args()
    ledger = Path(args.ledger).resolve()
    try:
        secure_existing(ledger)
        require_owner(ledger, args.run)
        if args.command == "attempt":
            return launch(args, ledger)
        if args.command == "usage":
            usage, _ = attempt_usage(ledger, list(ledger.iterdir()))
            options = read_json(ledger / CHECKPOINT)["options"]
            print(json.dumps({**usage, "budget": saved_budget(options)}))
            return 0
        state = save(ledger, read_json(Path(args.draft))) if args.command == "save" else resume(ledger, args.target_head)
        print(json.dumps(state))
        return 0
    except subprocess.CalledProcessError as error:
        print(f"Fix ledger: Git could not inspect the saved working state (exit {error.returncode}).", file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"Fix ledger: {error}", file=sys.stderr)
    return 11


if __name__ == "__main__":
    sys.exit(main())
