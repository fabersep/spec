#!/usr/bin/env python3
"""Score a generated feature index and its PRD/BDD pairs without modifying them."""

from __future__ import annotations

import argparse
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
STEP = re.compile(r"^[ \t]*[-*][ \t]+\*{0,2}(GIVEN|WHEN|THEN)\b\*{0,2}:?\*{0,2}[ \t]+\S", re.M)
LINK = re.compile(r"\[[^\]\n]+\]\(([^\s)]+)\)")
TOKEN = re.compile(r"(?<![\w$])[A-Za-z_$][\w$]*(?![\w$])")
PLACEHOLDER = re.compile(r"<[A-Za-z_][\w /-]*>|\{\{[^{}\n]+\}\}|\[(?:TODO|TBD)\]", re.I)
HTML_TAGS = {"<details>", "<summary>", "<kbd>", "<sub>", "<sup>"}


def read_document(path: Path) -> str:
    if not path.is_file() or path.is_symlink():
        return ""
    return COMMENTS.sub("", path.read_text(encoding="utf-8"))


def table_rows(document: str) -> list[list[str]]:
    return [
        [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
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


def scenario_coverage(prd: str, bdd: str, identifiers: set[str]) -> dict:
    requirement_counts = Counter(REQUIREMENT.findall(FENCES.sub("", prd)))
    requirements = set(requirement_counts)
    bdd = FENCES.sub("\n", bdd)
    matches = list(SCENARIO.finditer(bdd))
    headings = Counter(match[1] for match in matches)
    complete = set()
    code_identifiers = Counter()
    for match in matches:
        end = re.search(r"^#{1,6} ", bdd[match.end():], re.M)
        body = bdd[match.end():match.end() + end.start()] if end else bdd[match.end():]
        if STEP.findall(body) == ["GIVEN", "WHEN", "THEN"] and headings[match[1]] == 1:
            complete.add(match[1])
        # Paths and URLs are public touchpoints. Scan the remainder for supplied internal symbols.
        text = re.sub(r"`(?:https?://|/)[^`\n]+`", "", match[0] + body)
        code_identifiers.update(token for token in TOKEN.findall(text) if token in identifiers)

    covered = set()
    for row in table_rows(bdd):
        if len(row) < 5 or row[4] not in {"Pending", "Verified", "Failed"}:
            continue
        if row[0].removeprefix("AC-") in complete and row[0].startswith("AC-"):
            covered.update(re.findall(r"\bFR-(\d{2})\b", row[1]))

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
    }


def score(features: Path, identifiers: set[str]) -> dict:
    templates = {kind: (TEMPLATES / filename).read_text(encoding="utf-8") for kind, filename in (
        ("prd", "feature-prd.md"), ("acceptance_criteria", "feature-bdd.md")
    )}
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
        results[name] = {
            **scenario_coverage(prd, bdd, identifiers),
            "documents": {
                kind: {
                    **document_shape(document, templates[kind], slug, kind),
                    "placeholders": find_placeholders(document, templates[kind]),
                }
                for kind, document in (("prd", prd), ("acceptance_criteria", bdd))
            },
        }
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
    args = parser.parse_args()
    identifiers = set(args.identifiers.read_text(encoding="utf-8").split())
    if not identifiers or any(not TOKEN.fullmatch(symbol) for symbol in identifiers):
        parser.error("--identifiers must provide nonempty, whitespace-separated source identifiers")
    print(json.dumps(score(args.features, identifiers), indent=2))


if __name__ == "__main__":
    main()
