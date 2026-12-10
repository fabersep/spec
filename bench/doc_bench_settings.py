"""Shared CLI and record options for the Codex document benchmarks."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from context_bench import PreflightError, classify
from doc_scoring import key_fingerprint

SETTINGS_FILE = Path(__file__).with_name("codex-settings.json")
DEFAULT_CEILING = 400_000
MAX_ATTEMPTS = 3
NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")
EFFORT = re.compile(r"[a-zA-Z0-9_-]+")


def load_settings() -> dict:
    settings = json.loads(SETTINGS_FILE.read_text())
    for name, entry in settings.items():
        if (not NAME.fullmatch(name) or name == "direct" or not isinstance(entry, dict)
                or not isinstance(entry.get("model"), str) or not entry["model"].strip()
                or not isinstance(entry.get("effort"), str) or not EFFORT.fullmatch(entry["effort"])):
            raise ValueError(f"invalid Codex setting: {name}")
    return settings


def add_run_options(parser: argparse.ArgumentParser) -> None:
    identity = parser.add_mutually_exclusive_group(required=True)
    identity.add_argument("--setting", help="Name in bench/codex-settings.json.")
    identity.add_argument("--model")
    parser.add_argument("--effort", help="Direct-run effort (default: low).")
    parser.add_argument("--ceiling", type=int, default=DEFAULT_CEILING,
                        help="Post-call uncached token ceiling per attempt (default: 400000).")
    parser.add_argument("--timeout", type=int, default=420)
    parser.add_argument("--dry-run", action="store_true", help="Print the resolved plan without starting Codex.")


def resolve_setting(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.setting is None:
        args.setting, args.effort = "direct", args.effort or "low"
        if not args.model.strip() or not EFFORT.fullmatch(args.effort):
            parser.error("invalid model or effort")
        return
    if args.effort is not None:
        parser.error("--effort requires --model")
    selected = lookup_settings(parser, [args.setting])[args.setting]
    args.model, args.effort = selected["model"], selected["effort"]


def lookup_settings(parser: argparse.ArgumentParser, names: list[str]) -> dict:
    try:
        settings = load_settings()
    except (OSError, ValueError, AttributeError) as exc:
        parser.error(f"could not read Codex settings: {exc}")
    for name in names:
        if name not in settings:
            parser.error(f"unknown Codex setting {name!r}. Known settings: {', '.join(settings)}")
    return {name: settings[name] for name in names}


def run_identity(args: argparse.Namespace) -> dict:
    return {"cli": args.cli, "setting": args.setting, "model": args.model, "effort": args.effort}


def frozen_fingerprint(key: Path, *, required: bool) -> str:
    """Check the frozen SHA-256 sidecar while the key is still readable."""
    sidecar = key.with_name(key.name + ".sha256")
    try:
        fingerprint = key_fingerprint(key)
        if not required and not sidecar.exists():
            return fingerprint
        expected = sidecar.read_text().split()
    except OSError as exc:
        raise PreflightError("cannot read the answer key and its .sha256 sidecar") from exc
    if not expected or expected[0].lower() != fingerprint:
        raise PreflightError("answer key does not match its frozen SHA-256 sidecar")
    return fingerprint


def save_record(path: Path, record: dict) -> None:
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(record, indent=2) + "\n")
    pending.replace(path)


def doc_validity(metrics: dict, stderr: str, exit_code: int | None, leftover: list[int],
                 ceiling: bool, has_output: bool) -> tuple[str, str]:
    if ceiling:
        return "ceiling", "token-ceiling"
    validity, reason = classify(metrics, stderr, exit_code is None, leftover)
    if validity == "valid":
        if exit_code != 0:
            return "invalid", "nonzero-exit"
        if metrics["usage_incomplete"]:
            return "invalid", "usage-incomplete"
        if not has_output:
            return "invalid", "missing-output"
    return validity, reason
