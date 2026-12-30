#!/usr/bin/env python3
"""Hand out the questions of one review, one at a time, and keep the list of each turn.

  review_turns.py start <ledger> --engine-mode standalone|cross-model [--second-turn on|off] [--run ID]
      Begin the turns of this review and print the text of the first one. The second turn is off by default. While no turn is saved, a cross-model
      review can start again as standalone.
  review_turns.py save <ledger> --turn N --from FILE|- [--by author|reviewer] [--run ID]
      Save the list of the pending turn, number its findings (T1-1, T1-2, ...) and print the next text.
      Every finding starts with a line "### " and names its place; a turn that found nothing holds the line NOTHING FOUND.
      In cross-model mode --by says who did the turn.
  review_turns.py save <ledger> --turn 3 --not-needed REASON [--run ID]
      Leave the third turn out: only without any finding so far, when there is no document to compare with.
  review_turns.py show <ledger> [--turn N] [--run ID]
      Print the text of the pending turn again, for example when a review is continued.

Exit 0 done, 1 refused with the reason. The record helper checks the saved lists (review_result.py record)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from review_result import TURNS_NAME, _private_write, load_turns, redact_text
from ledger_safety import require_kind, require_owner, secure_existing  # review_result makes this module findable

HERE = Path(__file__).resolve().parent
MODES = ("standalone", "cross-model")
NOTHING = "NOTHING FOUND"
CLOSING = {
    "standalone": f"Save the list with `review_turns.py save`; the next question comes with it. If this turn found nothing, the list is the line `{NOTHING}`.",
    "cross-model": f"If this turn found nothing, write the line `{NOTHING}`. End your reply with the line `VERDICT: DONE`.",
}


class Refused(ValueError):
    """Nothing was saved; the message names the reason."""


def pending(state: dict) -> int | None:
    """The turn that comes next, or None when all are finished."""
    for turn in (1, 2, 3):
        if str(turn) not in state["turns"] and not (turn == 2 and state["second_turn"] == "off"):
            return turn
    return None


def _code_lines(lines: list[str]) -> set[int]:
    """The lines inside code blocks. A fence that is never closed opens no block, so it hides no finding."""
    inside, start = set(), 0
    while start < len(lines):
        end = start
        if match := re.match(r"\s*(`{3,}(?=[^`]*$)|~{3,})", lines[start]):
            fence = match[1]
            closing = re.compile(rf"\s*{re.escape(fence)}{re.escape(fence[0])}*\s*$")
            end = next((n for n in range(start + 1, len(lines)) if closing.match(lines[n])), start)
            inside.update(range(start, end + 1) if end > start else ())
        start = end + 1
    return inside


def number_findings(text: str, turn: int, strict: bool = True) -> tuple[str, dict[str, str]]:
    """Give each finding heading its number; headings inside a code block are not findings.

    When strict, a heading without a place is refused, because it is a section title and not a finding. The reply
    of an external reviewer cannot be written again, so there every heading keeps a number and nothing is lost."""
    lines, found, placed = [], {}, set()
    code = _code_lines(text.splitlines())
    for position, line in enumerate(text.splitlines()):
        if position not in code and (match := re.match(r"###\s+(?P<claim>\S.*)", line)):
            number = f"T{turn}-{len(found) + 1}"
            found[number] = match["claim"].strip()
            line = f"### {number} {found[number]}"
        elif found and re.search(r"\bplace\b", line, re.I):
            placed.add(f"T{turn}-{len(found)}")
        lines.append(line)
    # A reviewer that went through the whole turn may leave the closing line out; a new row without a heading is a lost finding.
    complete = not strict and re.search(r"^(## (Tried|One list)\b|\W*WRONG:)", text, re.M | re.I)
    if complete and re.search(r"^\|\W*new\b", text, re.M | re.I):
        complete = None
    if not found and not complete and not re.search(rf"^\W*{NOTHING}\W*$", text, re.M | re.I):
        raise Refused(f"no finding in this list: start each one with a line '### ', or write the line {NOTHING}")
    if strict and (titles := [claim for number, claim in found.items() if number not in placed]):
        raise Refused(f"no '- Place:' line under: {'; '.join(titles)}. Add it, or use '## ' for a heading that is not a finding")
    return "\n".join(lines).rstrip() + "\n", found


def question(state: dict, turn: int) -> str:
    mode = state["engine_mode"]
    lines = []
    for line in (HERE / f"turn-{turn}.md").read_text(encoding="utf-8").splitlines():
        if match := re.match(r"- \[(standalone|cross-model)\] (.*)", line):
            if match[1] != mode:
                continue
            line = f"- {match[2]}"
        lines.append(line)
    earlier = [f"- {number} {claim}" for done in state["turns"].values() for number, claim in done["findings"].items()]
    if earlier:
        lines += ["", "Findings so far:", *earlier]
    return "\n".join([*lines, "", CLOSING[mode]]) + "\n"


def next_step(state: dict) -> str:
    turn = pending(state)
    if turn:
        return question(state, turn)
    return f"All turns are finished. Now read {HERE / 'after-the-turns.md'} and go on with Step 5.\n"


def _store(ledger: Path, state: dict) -> None:
    _private_write(ledger / TURNS_NAME, json.dumps(state, indent=2, ensure_ascii=False) + "\n")


def _check_ledger(ledger: Path, run: str | None) -> None:
    secure_existing(ledger)
    require_kind(ledger, "pr-review")
    require_owner(ledger, run)


def start(ledger: Path, mode: str, second_turn: str, run: str | None = None) -> str:
    _check_ledger(ledger, run)
    begun = load_turns(ledger)
    fallback = begun and not begun["turns"] and (begun["engine_mode"], mode) == ("cross-model", "standalone")
    if begun and not fallback:
        raise Refused("the turns of this review have begun; use show to see the pending one")
    state = {"engine_mode": mode, "second_turn": second_turn, "turns": {}}
    _store(ledger, state)
    return next_step(state)


def _state(ledger: Path) -> dict:
    state = load_turns(ledger)
    if not state:
        raise Refused("the turns of this review have not begun; use start")
    return state


def _require_pending(state: dict, turn: int) -> None:
    due = pending(state)
    if due is None or turn < due:
        raise Refused(f"turn {turn} is already finished or left out")
    if turn > due:
        raise Refused(f"the list of turn {due} is missing; save it first")


def save(ledger: Path, turn: int, text: str | None, by: str | None = None, not_needed: str = "",
         run: str | None = None) -> str:
    _check_ledger(ledger, run)
    state = _state(ledger)
    _require_pending(state, turn)
    if text is None:
        if turn != 3 or any(done["findings"] for done in state["turns"].values()):
            raise Refused("only a third turn without earlier findings can be left out; it also makes the one list")
        if not not_needed.strip():
            raise Refused("say why the third turn is not needed")
        entry = {"status": "not-needed", "reason": redact_text(not_needed.strip())[0], "findings": {}}
    else:
        if state["engine_mode"] == "cross-model" and not by:
            raise Refused("say who did this turn: --by reviewer or --by author")
        if state["engine_mode"] == "standalone" and by == "reviewer":
            raise Refused("a standalone review has no external reviewer")
        numbered, found = number_findings(redact_text(text)[0], turn, strict=by != "reviewer")
        _private_write(ledger / f"turn-{turn}.md", numbered)
        entry = {"status": "done", "by": by or "author", "findings": found}
    state["turns"][str(turn)] = entry
    _store(ledger, state)
    saved = [f"Saved: {number} {claim}" for number, claim in entry["findings"].items()] or [f"Turn {turn} saved without findings."]
    return "\n".join(saved) + "\n\n" + next_step(state)


def show(ledger: Path, turn: int | None = None, run: str | None = None) -> str:
    _check_ledger(ledger, run)
    state = _state(ledger)
    if turn is not None:
        _require_pending(state, turn)
    return next_step(state)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    begin = sub.add_parser("start")
    begin.add_argument("--engine-mode", choices=MODES, required=True)
    begin.add_argument("--second-turn", choices=("on", "off"), default="off")
    keep = sub.add_parser("save")
    keep.add_argument("--turn", type=int, choices=(1, 2, 3), required=True)
    source = keep.add_mutually_exclusive_group(required=True)
    source.add_argument("--from", dest="source", help="file with the list, or - for standard input")
    source.add_argument("--not-needed", default="")
    keep.add_argument("--by", choices=("author", "reviewer"))
    again = sub.add_parser("show")
    again.add_argument("--turn", type=int, choices=(1, 2, 3))
    for command in (begin, keep, again):
        command.add_argument("ledger", type=Path)
        command.add_argument("--run", help="the run ID printed when the ledger was prepared")
    args = parser.parse_args(argv)
    try:
        if args.command == "start":
            text = start(args.ledger, args.engine_mode, args.second_turn, args.run)
        elif args.command == "save":
            raw = None
            if args.source is not None:
                raw = sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8")
            text = save(args.ledger, args.turn, raw, args.by, args.not_needed, args.run)
        else:
            text = show(args.ledger, args.turn, args.run)
    except (Refused, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
