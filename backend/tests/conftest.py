"""Test isolation: every test session gets a throw-away SQLite database."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

_TEST_DIR = Path(tempfile.mkdtemp(prefix="skillbridge-tests-"))
os.environ["SKILLBRIDGE_DB_URL"] = f"sqlite:///{(_TEST_DIR / 'skillbridge-test.db').as_posix()}"
os.environ["SKILLBRIDGE_MIGRATE_JSON"] = "false"
