#!/usr/bin/env python3
"""Score a generated feature index and its PRD/BDD pairs without modifying them."""

from __future__ import annotations

import argparse
import ast
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
FEATURE = re.compile(r"(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)")
COMMENTS = re.compile(r"<!--.*?-->", re.S)
FENCES = re.compile(r"^[ ]{0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n.*?^[ ]{0,3}(?P=fence)[ \t]*(?:\n|$)", re.M | re.S)
NUMBERED_HEADING = re.compile(r"^## (\d+)\. (.+)$", re.M)
REQUIREMENT = re.compile(r"^### FR-(\d{2}):[ \t]+\S", re.M)
SCENARIO = re.compile(r"^#{3,6} Scenario AC-(\d{2}):[ \t]+\S.*$", re.M)
STEP = re.compile(r"^[ \t]*[-*][ \t]+\*{0,2}(GIVEN|WHEN|THEN)\b\*{0,2}:?\*{0,2}[ \t]+(\S[^\n]*)", re.M)
THEN_CONTINUATION = re.compile(r"^[ \t]*[-*][ \t]+\*{0,2}AND\b\*{0,2}:?\*{0,2}[ \t]+", re.M)
LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
TOKEN = re.compile(r"(?<![\w$])[A-Za-z_$][\w$]*(?![\w$])")
PLACEHOLDER = re.compile(r"<[A-Za-z_][\w /-]*>|\{\{[^{}\n]+\}\}|\[(?:TODO|TBD)\]", re.I)
HTML_TAGS = {"<details>", "<summary>", "<kbd>", "<sub>", "<sup>"}
TEMPLATE_FILES = {"prd": "feature-prd.md", "acceptance_criteria": "feature-bdd.md"}
# Columns whose template cells hold an example value a writer could keep by mistake (BEN-60, BEN-61).
EXAMPLE_VALUE_COLUMNS = {"target release"}
JS_SUFFIXES = {".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx"}
MAX_TEST_FILE_BYTES = 1_048_576
JS_TOKEN = re.compile(
    r"//[^\n]*|/\*.*?\*/|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)"
    r"|(?P<token>[\w$]+|=>|!==?|[^\s])", re.S
)
OUTCOME_FILLER = set("a an and are as be been becomes by for from has have in is it of on that the to was were with".split())
NEGATION = {"not", "no", "never", "without", "!", "!=", "!=="}


def read_document(path: Path) -> str:
    if not path.is_file() or path.is_symlink():
        return ""
    return COMMENTS.sub("", path.read_text(encoding="utf-8"))


def table_rows(document: str) -> list[list[str]]:
    return [
        [re.sub(r"^`([^`]+)`$", r"\1", cell.strip()) for cell in line.strip().strip("|").split("|")]
        for line in document.splitlines() if line.lstrip().startswith("|")
    ]


def index_coverage(index: str, folders: set[str]) -> dict:
    row_counts = Counter()
    broken = set()
    incomplete_rows = 0
    has_header = False
    for block in re.findall(r"(?:^[ \t]*\|[^\n]+(?:\n|$))+", FENCES.sub("", index), re.M):
        rows = table_rows(block)
        header = [cell.lower() for cell in rows[0]]
        description = next((i for i, cell in enumerate(header) if cell in {"description", "summary", "scope", "capability"}), None)
        if "status" not in header or description is None:
            continue
        has_header = True
        status = header.index("status")
        for row in rows[2:]:
            complete, links = check_index_row(row, folders, status, description)
            row_counts.update(links["folders"])
            broken.update(links["broken"])
            incomplete_rows += not complete
    return {
        "present": bool(index.strip()),
        "has_status_and_description_columns": has_header,
        "folders": len(folders),
        "listed_once": sum(row_counts[folder] == 1 for folder in folders),
        "missing": sorted(folders - row_counts.keys()),
        "duplicate": sorted(folder for folder, count in row_counts.items() if count > 1),
        "broken_links": sorted(broken),
        "incomplete_rows": incomplete_rows,
    }


def check_index_row(row: list[str], folders: set[str], status: int, description: int) -> tuple[bool, dict]:
    listed = set()
    broken = set()
    for link in LINK.findall(" | ".join(row)):
        try:
            url = urlsplit(link)
        except ValueError:
            broken.add(link)
            continue
        target = unquote(url.path).removeprefix("./").rstrip("/")
        folder, _, filename = target.partition("/")
        if url.scheme or url.netloc or url.query or folder not in folders or filename not in (
            "", "prd.md", "acceptance_criteria.md"
        ):
            broken.add(link)
        else:
            listed.add(folder)
    complete = (
        len(listed) == 1 and not broken and len(row) > max(status, description)
        and row[status].strip("*` ").lower() == "draft"
        and row[description].strip("*` ").lower() not in {"", "—", "-", "n/a", "none"}
    )
    return complete, {"folders": listed, "broken": broken}


def document_shape(document: str, template: str, slug: str, kind: str) -> dict:
    front = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", document, re.S)
    fields = dict(re.findall(r"^([a-z_]+):[ \t]*([^\n#]+)", front[1], re.M)) if front else {}
    expected = {"id": f"feature.{slug}.{kind}", "type": kind, "feature": slug, "status": "draft"}
    missing_fields = [field for field, value in expected.items() if fields.get(field, "").strip() != value]
    value = fields.get("last_updated", "").strip()
    try:
        if date.fromisoformat(value).isoformat() != value:
            missing_fields.append("last_updated")
    except ValueError:
        missing_fields.append("last_updated")

    expected_sections = NUMBERED_HEADING.findall(FENCES.sub("", COMMENTS.sub("", template)))
    sections = NUMBERED_HEADING.findall(FENCES.sub("", document))
    return {
        "present": bool(document.strip()),
        "missing_or_invalid_frontmatter": missing_fields,
        "missing_sections": [title for number, title in expected_sections if (number, title) not in sections],
        "sections_in_order": sections == expected_sections,
    }


def resolve_templates(features: Path, template_dir: Path | None) -> dict[str, str]:
    """Use the fixture's own docs/templates first, then the template set the skill was given (BEN-58)."""
    local = features.parent / "templates"
    fixture = features.parent.parent.resolve()
    chosen = {}
    for kind, filename in TEMPLATE_FILES.items():
        path = local / filename
        # A symlinked file or directory must not pull a template from outside the fixture (F-8).
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(fixture):
            path = (template_dir or TEMPLATES) / filename
        chosen[kind] = path.read_text(encoding="utf-8")
    return chosen


def example_values(template: str) -> set[str]:
    """Literal values in the template's example-value columns; placeholders are not values."""
    values = set()
    for block in re.findall(r"(?:^[ \t]*\|[^\n]+(?:\n|$))+", FENCES.sub("", COMMENTS.sub("", template)), re.M):
        rows = table_rows(block)
        header = [cell.lower() for cell in rows[0]]
        for column, name in enumerate(header):
            if name not in EXAMPLE_VALUE_COLUMNS:
                continue
            for row in rows[2:]:
                value = row[column] if column < len(row) else ""
                if value and not PLACEHOLDER.search(value) and not value.startswith("["):
                    values.add(value)
    return values


def copied_example_values(document: str, template: str, evidence: set[str]) -> list[str]:
    """Template example values found in the same columns of the document without fixture evidence."""
    examples = example_values(template) - evidence
    found = []
    for block in re.findall(r"(?:^[ \t]*\|[^\n]+(?:\n|$))+", FENCES.sub("", document), re.M):
        rows = table_rows(block)
        header = [cell.lower() for cell in rows[0]]
        for column, name in enumerate(header):
            if name in EXAMPLE_VALUE_COLUMNS:
                found += [row[column] for row in rows[2:] if column < len(row) and row[column] in examples]
    return sorted(set(found))


def find_placeholders(document: str, template: str) -> list[str]:
    # Angle-bracket parameters inside literal API paths or CLI commands are notation.
    visible = re.sub(
        r"`[^`\n]*(?:/| --)[^`\n]*`",
        lambda match: re.sub(r"<[\w-]+>", "", match[0]),
        document,
    )
    visible = re.sub(r"<br\s*/?>", "", visible, flags=re.I)
    bracketed = set(re.findall(r"\[[^\]\n]+\](?![(:])", template)) - {"[ ]", "[x]", "[X]"}
    return [
        token for token in re.findall(rf"{PLACEHOLDER.pattern}|\[[^\]\n]+\](?!\()", visible, re.I)
        if token.lower() not in HTML_TAGS and (PLACEHOLDER.fullmatch(token) or token in bracketed)
    ]


def js_arguments_end(tokens: list[str], ends: dict[int, int], opening: int, keep: int) -> int:
    """Exclude optional assertion messages from the evidence."""
    index = opening + 1
    while index < ends[opening]:
        if tokens[index] == ",":
            keep -= 1
            if keep == 0:
                break
        index = ends.get(index, index) + 1
    return index


def js_test_assertions(source: str) -> dict[str, list[list[str]]]:
    """Read literal-named test/it callbacks and assertion calls without executing source."""
    tokens = [match[0] for match in JS_TOKEN.finditer(source) if match.lastgroup]
    ends = {}
    stack = []
    for index, token in enumerate(tokens):
        if token in {"(", "{", "["}:
            stack.append((index, token))
        elif token in {")", "}", "]"}:
            if not stack or stack[-1][1] != {")": "(", "}": "{", "]": "["}[token]:
                return {}
            start, _ = stack.pop()
            ends[start] = index
    callbacks = {}
    for index, token in enumerate(tokens):
        if token not in {"it", "test"} or tokens[index + 1:index + 2] != ["("] or index + 3 >= len(tokens):
            continue
        literal = tokens[index + 2]
        if literal[0] not in {'"', "'", "`"} or "${" in literal or tokens[index + 3] != ",":
            continue
        limit = ends.get(index + 1, index)
        callback = next((pos for pos in range(index + 4, limit) if tokens[pos] in {"=>", "function"}), limit)
        if tokens[callback:callback + 2] == ["=>", "{"]:
            end = ends.get(callback + 1, callback)
        elif callback < limit and tokens[callback] == "=>":
            end = limit
        elif callback < limit and tokens[callback] == "function":
            parameters = next((pos for pos in range(callback + 1, limit) if tokens[pos] == "("), limit)
            callback = ends.get(parameters, limit)
            end = ends.get(callback + 1, callback)
        else:
            continue
        name = re.sub(r"""\\(['"`\\])""", r"\1", literal[1:-1])
        callbacks[index] = (name, callback + 1, end)
    tests = {}
    for name, start, end in callbacks.values():
        assertions = []
        pos = start
        while pos < end:
            if pos in callbacks:
                # An assertion in an inner test belongs only to that test.
                pos = callbacks[pos][2] + 1
                continue
            first = tokens[pos]
            pos += 1
            if first not in {"assert", "expect"}:
                continue
            opening = pos
            operands = 1
            if first == "assert" and tokens[opening:opening + 1] == ["."]:
                method = tokens[opening + 1]
                operands = 1 if method in {"ok", "ifError", "fail"} else 2
                opening += 2
            if opening >= end or tokens[opening] != "(" or opening not in ends:
                continue
            closing = ends[opening]
            relevant = tokens[pos - 1:js_arguments_end(tokens, ends, opening, operands)]
            if first == "expect":
                matcher = closing + 1
                while tokens[matcher:matcher + 1] == ["."] and matcher + 2 < end:
                    if tokens[matcher + 2] == "(" and matcher + 2 in ends:
                        relevant.extend(tokens[closing + 1:ends[matcher + 2]])
                        break
                    matcher += 2
                else:
                    continue
            if tokens[pos:pos + 2] != [".", "fail"]:
                assertions.append(" ".join(relevant))
        tests.setdefault(name, []).append(assertions)
    return tests


def python_test_assertions(source: str) -> dict[str, list[list[str]]]:
    tree = ast.parse(source)
    tests = {}
    # Only top-level tests and class methods qualify. Prune nested functions when gathering assertions.
    groups = [("", tree.body), *((node.name + ".", node.body) for node in tree.body if isinstance(node, ast.ClassDef))]
    for prefix, nodes in groups:
        for test in nodes:
            if not isinstance(test, (ast.FunctionDef, ast.AsyncFunctionDef)) or not test.name.startswith("test"):
                continue
            assertions = []
            pending = list(test.body)
            while pending:
                node = pending.pop()
                if isinstance(node, ast.Assert):
                    assertions.append(ast.unparse(node.test))
                elif (
                    isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
                    and node.func.attr.startswith("assert")
                ):
                    method = node.func.attr
                    operands = 1 if method in {"assertTrue", "assertFalse", "assertIsNone", "assertIsNotNone"} else 2
                    assertions.append(" ".join([method, *(ast.unparse(arg) for arg in node.args[:operands])]))
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                    pending.extend(ast.iter_child_nodes(node))
            tests.setdefault(test.name, []).append(assertions)
            if prefix:
                tests.setdefault(prefix + test.name, []).append(assertions)
    return tests


def outcome_words(text: str) -> set[str]:
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return set(re.findall(r"[a-z0-9]+|!==?|!", text.casefold())) - OUTCOME_FILLER


def uncovered_outcomes(outcomes: list[str], assertions: list[str]) -> list[str]:
    """Conservative lexical check; equivalent wording may need human adjudication."""
    asserted = [outcome_words(assertion) for assertion in assertions]
    uncovered = []
    for outcome in outcomes:
        words = outcome_words(outcome)
        if not words - NEGATION or not any(
            words - NEGATION <= proof and bool(words & NEGATION) == bool(proof & NEGATION) for proof in asserted
        ):
            uncovered.append(outcome)
    return uncovered


def verified_evidence(repo: Path, row: list[str], outcomes: list[str], cached_files: dict) -> dict | None:
    evidence = row[5] if len(row) > 5 else row[4].removeprefix("`Verified`").strip(" ()")
    # table_rows unwraps one code span, which on its own cannot identify a file and test.
    spans = re.fullmatch(r"`([^`]+)`\s*(?:[,–—:-]\s*)?`([^`]+)`", evidence)
    if not spans or not outcomes:
        return {"reason": "missing-test-evidence" if not spans else "missing-then-outcome"}
    path, name = Path(spans[1]), spans[2]
    source = (repo / path).resolve()
    if path.is_absolute() or not source.is_relative_to(repo) or not source.is_file():
        return {"reason": "test-file-not-found"}
    if source not in cached_files:
        try:
            if source.stat().st_size > MAX_TEST_FILE_BYTES:
                cached_files[source] = {}
            else:
                text = source.read_text(encoding="utf-8")
                if source.suffix == ".py":
                    cached_files[source] = python_test_assertions(text)
                elif source.suffix in JS_SUFFIXES:
                    cached_files[source] = js_test_assertions(text)
                else:
                    cached_files[source] = {}
        except (OSError, UnicodeError, SyntaxError, ValueError, RecursionError, MemoryError):
            cached_files[source] = {}
    matches = cached_files[source].get(name, [])
    if len(matches) != 1:
        return {"reason": "test-not-found" if not matches else "test-name-ambiguous"}
    uncovered = uncovered_outcomes(outcomes, matches[0])
    return {"reason": "unmatched-then", "outcomes": uncovered} if uncovered else None


def scenario_coverage(prd: str, bdd: str, identifiers: set[str], repo: Path | None = None) -> dict:
    requirement_counts = Counter(REQUIREMENT.findall(FENCES.sub("", prd)))
    requirements = set(requirement_counts)
    bdd = FENCES.sub("\n", bdd)
    matches = list(SCENARIO.finditer(bdd))
    headings = Counter(match[1] for match in matches)
    complete = set()
    code_identifiers = Counter()
    outcomes_by_scenario = {}
    for match in matches:
        end = re.search(r"^#{1,6} ", bdd[match.end():], re.M)
        body = bdd[match.end():match.end() + end.start()] if end else bdd[match.end():]
        steps = list(STEP.finditer(body))
        if [step[1] for step in steps] == ["GIVEN", "WHEN", "THEN"] and headings[match[1]] == 1:
            complete.add(match[1])
        if headings[match[1]] == 1:
            outcomes = []
            for index, step in enumerate(steps):
                if step[1] != "THEN":
                    continue
                end = steps[index + 1].start() if index + 1 < len(steps) else len(body)
                continuation = body[step.end():end].split("\n\n", 1)[0]
                clauses = THEN_CONTINUATION.sub(" AND ", step[2] + continuation)
                for clause in re.split(r"\s+AND\s+", clauses):
                    clause = clause.strip()
                    if not clause:
                        continue
                    # A lowercase conjunction can join wording inside one outcome. Only split
                    # when both sides read as predicates (for example "status is 200 and list is empty").
                    outcomes.extend(re.split(r"\s+and\s+(?=[^,;]+\b(?:is|are|has|have)\b)", clause))
            outcomes_by_scenario["AC-" + match[1]] = outcomes
        # Paths and URLs are public touchpoints. Scan the remainder for supplied internal symbols.
        text = re.sub(r"`(?:https?://|/)[^`\n]+`", "", match[0] + body)
        code_identifiers.update(token for token in TOKEN.findall(text) if token in identifiers)

    covered = set()
    partial_verified = []
    checked_tests = 0
    cached_files = {}
    for row in table_rows(bdd):
        if len(row) < 5 or not re.fullmatch(r"AC-\d{2}", row[0]):
            continue
        status = "Verified" if re.match(r"^`Verified`\s", row[4]) else row[4]
        if status not in {"Pending", "Verified", "Failed"}:
            continue
        if row[0].removeprefix("AC-") in complete:
            covered.update(re.findall(r"\bFR-(\d{2})\b", row[1]))
        if status == "Verified" and repo is not None:
            checked_tests += 1
            result = verified_evidence(repo, row, outcomes_by_scenario.get(row[0], []), cached_files)
            if result:
                partial_verified.append({"scenario": row[0], **result})

    return {
        "requirements": len(requirements),
        "mapped_requirements": len(requirements & covered),
        "coverage_complete": bool(requirements) and requirements == covered and all(
            count == 1 for count in requirement_counts.values()
        ),
        "unmapped_requirements": [f"FR-{number}" for number in sorted(requirements - covered)],
        "dangling_requirement_refs": [f"FR-{number}" for number in sorted(covered - requirements)],
        "duplicate_requirements": [
            f"FR-{number}" for number in sorted(requirements) if requirement_counts[number] > 1
        ],
        "scenario_headings": len(matches),
        "complete_scenarios": len(complete),
        "code_identifier_occurrences": sum(code_identifiers.values()),
        "code_identifiers": dict(sorted(code_identifiers.items())),
        "verified_evidence_checked": checked_tests,
        "partial_verified": partial_verified,
    }


def score(
    features: Path,
    identifiers: set[str],
    template_dir: Path | None = None,
    evidence: dict[str, set[str]] | None = None,
    baseline: Path | None = None,
    repo: Path | None = None,
) -> dict:
    """Score generated feature docs.

    template_dir: the template set the skill was given (default: this repository's templates).
    evidence: template example values the fixture supports, per feature slug (BEN-60): a value is
        accepted only in the feature whose slug it is given for.
    baseline: the docs/features directory before the run; a document that existed there is an
    update and is checked against its own previous headings, not the template (BEN-59).
    """
    templates = resolve_templates(features, template_dir)
    repo = (repo if repo is not None else features.parent.parent).resolve()
    evidence = evidence or {}
    entries = list(features.iterdir()) if features.is_dir() and not features.is_symlink() else []
    folders = {
        path.name: path for path in entries
        if FEATURE.fullmatch(path.name) and path.is_dir() and not path.is_symlink()
    }
    index = read_document(features / "README.md") if entries else ""
    results = {}
    for name, path in sorted(folders.items()):
        slug = FEATURE.fullmatch(name)[2]
        prd = read_document(path / "prd.md")
        bdd = read_document(path / "acceptance_criteria.md")
        documents = {}
        for kind, document in (("prd", prd), ("acceptance_criteria", bdd)):
            previous = read_document(baseline / name / f"{kind}.md") if baseline else ""
            shape_source = previous if previous.strip() else templates[kind]
            documents[kind] = {
                **document_shape(document, shape_source, slug, kind),
                "headings_checked_against": "previous" if previous.strip() else "template",
                "placeholders": find_placeholders(document, templates[kind]),
                "copied_example_values": copied_example_values(document, templates[kind], evidence.get(slug, set())),
            }
        results[name] = {**scenario_coverage(prd, bdd, identifiers, repo), "documents": documents}
    return {
        "index": {
            **index_coverage(index, set(folders)),
            "placeholders": find_placeholders(index, ""),
            "unrecognized_entries": sorted(path.name for path in entries
                                           if path.name != "README.md" and path.name not in folders),
        },
        "features": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("features", type=Path, help="Generated docs/features directory")
    parser.add_argument("--identifiers", type=Path, required=True, help="Case-sensitive internal source symbols, one per line")
    parser.add_argument("--template-dir", type=Path, help="Template set the skill was given (default: this repository's templates)")
    parser.add_argument("--evidence-value", action="append", default=[], metavar="SLUG=VALUE",
                        help="Template example value the fixture supports for one feature slug; repeatable")
    parser.add_argument("--baseline", type=Path, help="docs/features before the run; existing documents keep their own headings")
    parser.add_argument("--repo", type=Path, help="Fixture root for reading cited tests (defaults to two levels above features)")
    args = parser.parse_args()
    identifiers = set(args.identifiers.read_text(encoding="utf-8").split())
    if not identifiers or any(not TOKEN.fullmatch(symbol) for symbol in identifiers):
        parser.error("--identifiers must provide nonempty, whitespace-separated source identifiers")
    evidence: dict[str, set[str]] = {}
    for entry in args.evidence_value:
        slug, separator, value = entry.partition("=")
        if not separator or not slug or not value:
            parser.error("--evidence-value must be SLUG=VALUE")
        evidence.setdefault(slug, set()).add(value)
    print(json.dumps(score(args.features, identifiers, args.template_dir, evidence, args.baseline, args.repo), indent=2))


if __name__ == "__main__":
    main()
