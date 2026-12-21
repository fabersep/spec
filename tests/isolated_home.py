"""Runner tests must never read or write the developer's own Claude folder."""

import os
import tempfile
from unittest import mock


def isolate_home(add_cleanup) -> None:
    """Point the home folder at a temporary one and clear the Claude folder overrides."""
    home = tempfile.TemporaryDirectory()
    add_cleanup(home.cleanup)
    environ = mock.patch.dict(os.environ, {"HOME": home.name, "USERPROFILE": home.name})
    environ.start()
    add_cleanup(environ.stop)
    for name in ("CLAUDE_CONFIG_DIR", "CLAUDE_SECURESTORAGE_CONFIG_DIR"):
        os.environ.pop(name, None)
