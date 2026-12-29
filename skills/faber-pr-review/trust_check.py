#!/usr/bin/env python3
"""May the code of a pull request run without a question? (feature 03 FR-12)

  trust_check.py <owner/repository> <number> --head SHA

Reads GitHub through `gh`, never the text of the pull request or commit author names. The answer is
"trusted" only when the head branch is in the same repository, the list of pushes reaches back to the
creation of the branch and ends at the reviewed commit, and the author and every account that pushed is
a person with write permission. Everything else, a failed request included, is "ask".
Exit 0 trusted, 10 ask. The last line names the reason."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from urllib.parse import quote

WRITERS = ("admin", "maintain", "write")
TIMEOUT = 60


class Ask(Exception):
    """A condition that is not met or cannot be established."""


def gh(*args: str) -> str:
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Ask(f"GitHub could not be asked ({type(error).__name__})") from error
    if done.returncode != 0:
        raise Ask(f"GitHub refused the request: gh {args[0]} {args[1]}")
    return done.stdout


def pushes(repository: str, branch: str) -> list[dict]:
    """Every listed change of the branch, newest first, read to the end of the list."""
    out = gh("api", "--paginate", f"repos/{repository}/activity?per_page=100&ref={quote('refs/heads/' + branch, safe='')}",
             "--jq", ".[] | {kind: .activity_type, login: .actor.login, type: .actor.type, after: .after} | tojson")
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def check(repository: str, number: str, head: str) -> str:
    pull = json.loads(gh("pr", "view", number, "--repo", repository, "--json",
                         "isCrossRepository,author,headRefName,headRefOid"))
    if pull["isCrossRepository"] is not False:
        raise Ask("the change comes from a fork")
    if pull["headRefOid"] != head:
        raise Ask("the pull request has another head than the reviewed commit")
    author = pull.get("author") or {}
    if author.get("is_bot") or not author.get("login"):
        raise Ask("the author is not a person")
    listed = pushes(repository, pull["headRefName"])
    if not listed or listed[0]["after"] != head:
        raise Ask("the last listed push is not the reviewed commit")
    if listed[-1]["kind"] != "branch_creation":
        raise Ask("the list of pushes does not reach back to the creation of the branch")
    people = {author["login"]}
    for push in listed:
        if push["type"] != "User" or not push["login"]:
            raise Ask(f"{push['login'] or 'an unknown account'} pushed to the branch and is not a person")
        people.add(push["login"])
    for login in sorted(people):
        allowed = json.loads(gh("api", f"repos/{repository}/collaborators/{quote(login, safe='')}/permission",
                                "--jq", "{permission: .permission, type: .user.type} | tojson"))
        if allowed["type"] != "User" or allowed["permission"] not in WRITERS:
            raise Ask(f"{login} has no write permission")
    return f"same repository; write permission: {', '.join(sorted(people))}; {len(listed)} listed pushes"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repository")
    parser.add_argument("number")
    parser.add_argument("--head", required=True, help="the full reviewed commit hash")
    args = parser.parse_args(argv)
    try:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository) or not args.number.isdigit():
            raise Ask("the target is not a GitHub pull request")
        print(f"trusted: {check(args.repository, args.number, args.head)}")
        return 0
    except Ask as reason:
        print(f"ask: {reason}")
    except (json.JSONDecodeError, KeyError, TypeError):
        print("ask: GitHub gave an unexpected answer")
    return 10


if __name__ == "__main__":
    sys.exit(main())
