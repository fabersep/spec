"""Owner-only run ledgers for faber-discuss, faber-pr-review and faber-pr-review-and-fix.

Every helper validates the ledger path before it writes: each existing component of the given and the
resolved path must be a directory owned by the current user or the administrator account that other
users cannot write to (unless it has the sticky bit). The ledger itself is a real directory of the
current user. New directories are created 0700 and records 0600 at creation; a tightening pass removes
group and other access from the ledger's own entries without following links. Only POSIX permission
bits are checked; access control lists are not inspected. Systems without POSIX permissions (Windows)
are allowed with a one-time note."""

from __future__ import annotations

import contextlib
import errno
import json
import os
import secrets
import stat
import sys
from pathlib import Path

LEDGER_MARKER = ".faber-ledger.json"
LOCK_NAME = ".lock"
OWNER_NAME = ".owner.json"
KINDS = ("discuss", "pr-review", "review-fix")
DISCUSS_PHASES = ("both", "discuss", "spec")
POSIX = os.name == "posix"
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
DIRECTORY = getattr(os, "O_DIRECTORY", 0)
_noted = False


class LedgerError(ValueError):
    """The ledger path or one of its records is unsafe or unusable; the message names the recovery."""


def _uid() -> int:
    return os.getuid()


def _mode_of(path: Path) -> int:
    return path.lstat().st_mode


def _note_platform() -> None:
    global _noted
    if not POSIX and not _noted:
        _noted = True
        print("note: this system does not enforce POSIX permissions; ledger records are not owner-only here",
              file=sys.stderr)


def _owner_ok(info: os.stat_result) -> bool:
    return info.st_uid in (_uid(), 0)


def _check_component(path: Path, info: os.stat_result) -> None:
    if stat.S_ISLNK(info.st_mode):
        if not _owner_ok(info):
            raise LedgerError(f"{path} is a link owned by another user; choose a ledger path under your own folders")
        return
    if not stat.S_ISDIR(info.st_mode):
        raise LedgerError(f"{path} is not a folder; choose another ledger path")
    if not _owner_ok(info):
        raise LedgerError(f"{path} belongs to another user; choose a ledger path under your own folders")
    if info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX:
        raise LedgerError(
            f"{path} can be changed by other users; choose a ledger path whose folders only you can change"
        )


def _components(path: Path) -> list[Path]:
    parts = path.parts
    return [Path(*parts[: index + 1]) for index in range(len(parts))]


def check_ancestors(ledger: Path) -> None:
    """Inspect every existing ancestor of the given and the resolved path without following links."""
    if not POSIX:
        return
    given = Path(os.path.abspath(ledger))
    for candidate in (given, given.resolve()):
        for component in _components(candidate)[:-1]:
            try:
                info = component.lstat()
            except FileNotFoundError:
                break
            _check_component(component, info)


def _check_leaf(ledger: Path) -> os.stat_result:
    info = ledger.lstat()
    if stat.S_ISLNK(info.st_mode):
        raise LedgerError(f"{ledger} is a link; give the real ledger folder instead")
    if not stat.S_ISDIR(info.st_mode):
        raise LedgerError(f"{ledger} is not a folder; choose another ledger path")
    if POSIX and info.st_uid != _uid():
        raise LedgerError(f"{ledger} belongs to another user; choose a ledger path under your own folders")
    return info


def _confirm_private(path: Path) -> None:
    if POSIX and _mode_of(path) & 0o077:
        raise LedgerError(
            f"owner-only access to {path} could not be confirmed (the file system may ignore permissions); "
            "choose a ledger path on a local disk"
        )


def _confirm_fd_private(handle: int, path: Path) -> None:
    if os.fstat(handle).st_mode & 0o077:
        raise LedgerError(
            f"owner-only access to {path} could not be confirmed (the file system may ignore permissions); "
            "choose a ledger path on a local disk"
        )


def _make_private_dirs(ledger: Path) -> None:
    missing = []
    current = Path(os.path.abspath(ledger))
    while not os.path.lexists(current):
        missing.append(current)
        current = current.parent
    for folder in reversed(missing):
        try:
            os.mkdir(folder, 0o700)
        except FileExistsError as error:
            if folder == missing[0]:
                raise LedgerError(f"{ledger} was just taken by another run; choose a new ledger path") from error
        if POSIX:
            _check_leaf(folder)
            _confirm_private(folder)


def _tighten_entry(dir_fd: int, name: str, where: Path) -> None:
    try:
        info = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:  # Removed by its writer after the listing; nothing left to tighten.
        return
    path = where / name
    if stat.S_ISLNK(info.st_mode):
        raise LedgerError(f"{path} is a link inside the ledger; remove it or choose a new ledger")
    if stat.S_ISDIR(info.st_mode):
        child = os.open(name, os.O_RDONLY | DIRECTORY | NOFOLLOW, dir_fd=dir_fd)
        try:
            _tighten_dir(child, path)
        finally:
            os.close(child)
        return
    if not stat.S_ISREG(info.st_mode):
        raise LedgerError(f"{path} is not a regular file; remove it or choose a new ledger")
    if info.st_nlink > 1:
        raise LedgerError(f"{path} has another hard link; remove it or choose a new ledger")
    if not info.st_mode & 0o077:
        return
    try:
        handle = os.open(name, os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=dir_fd)
    except OSError as error:
        raise LedgerError(f"{path} cannot be opened to tighten its permissions ({error.strerror})") from error
    try:
        opened = os.fstat(handle)
        if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
            raise LedgerError(f"{path} changed while it was checked; inspect the ledger")
        os.fchmod(handle, stat.S_IMODE(opened.st_mode) & ~0o077)
        _confirm_fd_private(handle, path)
    finally:
        os.close(handle)


def _tighten_dir(dir_fd: int, where: Path) -> None:
    info = os.fstat(dir_fd)
    if info.st_uid != _uid():
        raise LedgerError(f"{where} belongs to another user; choose a new ledger")
    if info.st_mode & 0o077:
        os.fchmod(dir_fd, stat.S_IMODE(info.st_mode) & ~0o077)
        _confirm_fd_private(dir_fd, where)
    for name in sorted(os.listdir(dir_fd)):
        _tighten_entry(dir_fd, name, where)


def tighten(ledger: Path) -> None:
    """Remove group and other access from the ledger and its own entries, never following links."""
    if not POSIX:
        return
    _check_leaf(ledger)
    handle = os.open(ledger, os.O_RDONLY | DIRECTORY | NOFOLLOW)
    try:
        _tighten_dir(handle, ledger)
    finally:
        os.close(handle)
    _confirm_private(ledger)


def secure_existing(ledger: Path) -> None:
    """Validate an existing ledger and tighten it before a helper reads or writes it."""
    _note_platform()
    if not os.path.lexists(ledger):
        raise LedgerError(f"ledger {ledger} does not exist; check the path or start a new run")
    check_ancestors(ledger)
    _check_leaf(ledger)
    with ledger_lock(ledger):
        tighten(ledger)


def _read_json(path: Path) -> dict | None:
    # Evidence is read before the folder is accepted, so only the record itself must not be a link.
    try:
        handle = os.open(path, os.O_RDONLY | NOFOLLOW)
        with os.fdopen(handle, "rb") as stream:
            value = json.loads(stream.read().decode("utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LedgerError(f"{path} cannot be read ({error}); inspect or restore it") from error
    if not isinstance(value, dict):
        raise LedgerError(f"{path} does not hold a JSON object; inspect or restore it")
    return value


def ledger_kind(ledger: Path) -> str | None:
    """The flow that owns the ledger, from positive evidence only."""
    marker = _read_json(ledger / LEDGER_MARKER)
    if marker is not None:
        kind = marker.get("kind")
        if kind not in KINDS:
            raise LedgerError(f"{ledger / LEDGER_MARKER} names an unknown flow; inspect the ledger")
        return kind
    run = _read_json(ledger / "run.json")
    if run is not None:
        if run.get("phase") == "review-fix":
            return "review-fix"
        if run.get("phase") in DISCUSS_PHASES:
            return "discuss"
        raise LedgerError(f"{ledger / 'run.json'} has an unknown phase; inspect the run record")
    return None


def _legacy_review_matches(ledger: Path, target: str, base: str, head: str) -> bool:
    # Only the saved review state identifies the review; prompt text can quote other targets.
    result = _read_json(ledger / "result.json")
    if result is None:
        return False
    return (result.get("target"), result.get("base_sha"), result.get("head_sha")) == (target, base, head)


def _owner(ledger: Path) -> dict | None:
    return _read_json(ledger / OWNER_NAME)


def claim(ledger: Path) -> str:
    """Make a new run the first owner of a review ledger; of two simultaneous runs only one succeeds."""
    run = secrets.token_hex(4)
    owner = json.dumps({"run": run, "taken_over": False}).encode("utf-8") + b"\n"
    if not publish_record(ledger / OWNER_NAME, owner):
        raise LedgerError(f"{ledger} was just taken by another run; choose a new ledger path")
    return run


def take_over(ledger: Path) -> str:
    """Give a review ledger to the run that explicitly continues it; the earlier run loses it."""
    with ledger_lock(ledger):
        run = secrets.token_hex(4)
        write_record(ledger / OWNER_NAME, json.dumps({"run": run, "taken_over": True}).encode("utf-8") + b"\n")
    return run


def require_owner(ledger: Path, run: str | None) -> None:
    """Refuse a run that no longer owns the review.

    A ledger without an owner record is older or belongs to a discussion. Until a review is taken over
    there is only one run, so a missing run ID is not ambiguous and is accepted."""
    owner = _owner(ledger)
    if owner is None or run == owner.get("run") or (not run and not owner.get("taken_over")):
        return
    raise LedgerError(
        f"{ledger} was continued by another run, or the run ID is wrong; stop here: write nothing to this "
        "ledger, start no reviewer round and edit no file. The run that continued it passes its own --run ID"
    )


def prepare(ledger: Path, kind: str, *, new_run: bool, legacy: tuple[str, str, str] | None = None,
            continuing: bool = False, run: str | None = None) -> str | None:
    """Create or accept an owner-only ledger for `kind` before the flow's first write; return the run ID of a review.

    A new run needs a missing path or an empty folder of the current user. An existing ledger needs positive
    evidence that it belongs to the flow; an unrelated folder is refused before anything changes. The folder of
    a review is accepted only for the run that owns it, or when that review is explicitly continued."""
    _note_platform()
    if kind not in KINDS:
        raise LedgerError(f"unknown ledger kind {kind}")
    check_ancestors(ledger)
    if not os.path.lexists(ledger):
        _make_private_dirs(ledger)
    else:
        _check_leaf(ledger)
        entries = os.listdir(ledger)
        if entries:
            if new_run and "run.json" in entries:
                raise LedgerError(f"{ledger} already holds a run; continue it instead of starting a new one")
            if new_run:
                raise LedgerError(f"{ledger} is not empty; choose a new ledger path")
            found = ledger_kind(ledger)
            if found is None and legacy and kind == "pr-review" and _legacy_review_matches(ledger, *legacy):
                found = kind
            accepted = {"pr-review": ("pr-review", "review-fix")}.get(kind, (kind,))
            if found not in accepted:
                raise LedgerError(
                    f"{ledger} is not a {kind} ledger; choose a new ledger path (nothing was changed)"
                )
            if kind == "pr-review" and not (continuing or legacy):
                owner = _owner(ledger)
                # A review-and-fix ledger from before run IDs: its own review has not recorded anything yet.
                unrecorded = found == "review-fix" and owner is None and not {"verified.json", "result.json"} & set(entries)
                if not unrecorded and (not run or owner is None or owner.get("run") != run):
                    raise LedgerError(
                        f"{ledger} already belongs to another review; choose a new ledger path, or pass --continue "
                        "when the user asked to continue that review (nothing was changed)"
                    )
                tighten(ledger)
                return run or claim(ledger)
            if kind == "pr-review":
                tighten(ledger)
                _mark(ledger, kind)
                return take_over(ledger)
    tighten(ledger)
    if kind == "discuss":
        return None
    # The owner record comes first: a folder that two runs prepare at once goes to the one that writes it.
    owned = claim(ledger)
    if kind == "pr-review":
        _mark(ledger, kind)
    return owned


def _mark(ledger: Path, kind: str) -> None:
    if ledger_kind(ledger) is None:
        with open_record(ledger / LEDGER_MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL) as handle:
            handle.write(json.dumps({"kind": kind}).encode("utf-8") + b"\n")


def require_kind(ledger: Path, caller: str) -> None:
    """Check the caller's stated flow against the ledger's own evidence."""
    found = ledger_kind(ledger)
    if caller == "discuss":
        if found != "discuss":
            raise LedgerError(
                f"{ledger} has no valid discussion run record; initialize it with discuss_log.py init, "
                "or pass the caller mode of the flow that owns it"
            )
        return
    accepted = {"pr-review": ("pr-review", "review-fix"), "fix": ("review-fix",)}[caller]
    if found not in accepted:
        raise LedgerError(f"{ledger} is not a {caller} ledger; prepare it with discuss_log.py prepare first")


@contextlib.contextmanager
def open_record(path: Path, flags: int, mode: int = 0o600):
    """Open a ledger record through a handle on its folder, never following a link."""
    folder = os.open(path.parent, os.O_RDONLY | DIRECTORY | NOFOLLOW) if POSIX else None
    try:
        if folder is not None:
            info = os.fstat(folder)
            if info.st_uid != _uid() or info.st_mode & 0o077:
                raise LedgerError(f"{path.parent} is not an owner-only folder; run discuss_log.py protect")
        try:
            handle = os.open(path.name if folder is not None else path, (flags & ~os.O_TRUNC) | NOFOLLOW, mode,
                             dir_fd=folder)
        except OSError as error:
            if error.errno in (errno.ELOOP, errno.EMLINK):
                raise LedgerError(f"{path} is a link inside the ledger; remove it or choose a new ledger") from error
            raise
        info = os.fstat(handle)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
            os.close(handle)
            raise LedgerError(f"{path} is not a single regular file; inspect the ledger")
        if flags & os.O_TRUNC:
            os.ftruncate(handle, 0)
        if not flags & (os.O_WRONLY | os.O_RDWR):
            kind = "rb"
        else:
            kind = "ab" if flags & os.O_APPEND else "wb"
        with os.fdopen(handle, kind) as stream:
            yield stream
    finally:
        if folder is not None:
            os.close(folder)


def write_record(path: Path, data: bytes, *, exclusive: bool = False) -> None:
    flags = os.O_WRONLY | os.O_CREAT | (os.O_EXCL if exclusive else os.O_TRUNC)
    with open_record(path, flags) as handle:
        handle.write(data)


def append_record(path: Path, data: bytes) -> None:
    with open_record(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND) as handle:
        handle.write(data)


def read_record(path: Path) -> bytes:
    with open_record(path, os.O_RDONLY) as handle:
        return handle.read()


def publish_record(path: Path, data: bytes) -> bool:
    """Publish a complete, durable record in one step; False when the name is already taken."""
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open_record(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL) as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.link(temporary, path)
    except FileExistsError:
        return False
    finally:
        os.unlink(temporary)
    if POSIX:  # Make the published name itself durable, not only the file contents.
        folder = os.open(path.parent, os.O_RDONLY | DIRECTORY | NOFOLLOW)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)
    return True


@contextlib.contextmanager
def ledger_lock(ledger: Path):
    """Hold an exclusive per-ledger lock for accounting reads and writes."""
    try:
        import fcntl
    except ImportError:  # Systems without fcntl rely on exclusive record creation alone.
        yield
        return
    # The lock is taken before an older ledger is tightened, so only the lock file itself must not be a link.
    try:
        handle = os.open(ledger / LOCK_NAME, os.O_WRONLY | os.O_CREAT | os.O_APPEND | NOFOLLOW
                         | getattr(os, "O_NONBLOCK", 0), 0o600)
    except OSError as error:
        raise LedgerError(f"{ledger / LOCK_NAME} is not this ledger's lock file ({error.strerror}); remove it") from error
    try:
        info = os.fstat(handle)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1 or (POSIX and info.st_uid != _uid()):
            raise LedgerError(f"{ledger / LOCK_NAME} is not this ledger's lock file; remove it")
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
    finally:
        os.close(handle)
