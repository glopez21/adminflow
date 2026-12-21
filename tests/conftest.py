"""Shared test environment.

The auth middleware fails closed when it sees the shipped default API keys.
Set non-default values before importing the app so test collection never
depends on a developer's local ``.env``.
"""

import os
import tempfile
from pathlib import Path

os.environ.setdefault("API_KEY_ADMIN", "test-admin-key")
os.environ.setdefault("API_KEY_AUTOMATION", "test-automation-key")
os.environ.setdefault("API_KEY_READONLY", "test-readonly-key")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-32-bytes-minimum")
os.environ.setdefault("ADMIN_USER", "admin")
os.environ.setdefault("ADMIN_PASSWORD", "test-admin-password")
# Keep tests self-contained; never touch a developer's local AdminFlow DB.
# A file-backed SQLite URL is used because this project's engine config passes
# QueuePool options, which SQLite's in-memory SingletonThreadPool rejects.
_test_db = Path(tempfile.gettempdir()) / "adminflow-test.db"
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_test_db.as_posix()}")
