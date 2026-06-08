"""SQLite connection helper."""

import sqlite3
from pathlib import Path

from config.settings import Config


def get_connection():
    """Return a SQLite connection with Row factory."""
    db_path = Path(Config.DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn
