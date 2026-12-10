"""Shared pytest fixtures for reBorn_i test suites."""

import os
import sys
from pathlib import Path

import pytest

# Ensure project root is importable
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Configure safe isolated defaults before app settings load
os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("JWT_SECRET_KEY", "test-only-jwt-secret-key-at-least-32-chars")
os.environ.setdefault("OPENAI_API_KEY", "")


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    """Point database engine at an isolated temporary SQLite database."""
    import app.utils.database as db_mod
    from app.config.settings import get_settings

    db_file = tmp_path / "test_reborn.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    get_settings.cache_clear()
    db_mod._engine = None
    db_mod._session_factory = None
    yield db_file
    db_mod._engine = None
    db_mod._session_factory = None
    get_settings.cache_clear()
