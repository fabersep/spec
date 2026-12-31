"""Name the ledger folder of one pull request review, the same way for every agent.

The repository name comes from the full repository path of the `origin` remote, so two checkouts of one
repository share it. Without a hosted remote it is the folder of the main checkout."""

from __future__ import annotations

import os
import re
import secrets
import subprocess
from datetime import date
from pathlib import Path

from ledger_safety import LedgerError

SCP_REMOTE = re.compile(r"^(?:[^/@]+@)?(?P<host>[^/:]{2,}):(?P<path>[^/].*)$")
URL_REMOTE = re.compile(r"^(?:https?|ssh|git)://[^/]+/(?P<path>.+)$")


def _git(repo: Path, *args: str) -> str:
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=15, env=env)
    return done.stdout.strip() if done.returncode == 0 else ""


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9._]+", "-", text.lower()).strip("-._")


def repository_name(repo: Path) -> str:
    remote = _git(repo, "config", "--get", "remote.origin.url")
    match = URL_REMOTE.match(remote) or SCP_REMOTE.match(remote)
    if match and (name := _slug(match["path"].rstrip("/").removesuffix(".git"))):
        return name
    common = _git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        raise LedgerError(f"{repo} is not a Git checkout; pass the user's checkout as --repo")
    folder = Path(common)
    return _slug((folder.parent if folder.name == ".git" else folder).name.removesuffix(".git")) or "repository"


def target_name(target: str) -> str:
    pull = re.fullmatch(r"#?(\d+)", target.strip()) or re.search(r"/(?:pull|merge_requests|pullrequest)/(\d+)", target)
    return f"pr-{pull[1]}" if pull else _slug(target)[:60].strip("-._") or "target"


def new_ledger_path(repo: Path, target: str, *, fix: bool = False) -> Path:
    home = Path(os.environ.get("FABER_USER_HOME") or Path.home())
    name = f"{date.today().isoformat()}-{target_name(target)}{'-fix' if fix else ''}-{secrets.token_hex(3)}"
    return home / ".faber" / "reviews" / repository_name(repo) / name
