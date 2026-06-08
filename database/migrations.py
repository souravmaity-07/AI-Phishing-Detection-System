"""
Database migrations for existing installations.
Run automatically from scripts/init_db.py
"""

from database.db import get_connection


def migrate_url_scans_table():
    """
    Add risk_score columns to url_scans if they were created with an older schema.
    Safe to run multiple times (checks column existence first).
    """
    conn = get_connection()
    cursor = conn.execute("PRAGMA table_info(url_scans)")
    columns = {row[1] for row in cursor.fetchall()}

    new_columns = {
        "risk_score": "REAL DEFAULT 0",
        "risk_level": "TEXT DEFAULT 'low'",
        "phishing_probability": "REAL DEFAULT 0",
    }

    for col_name, col_type in new_columns.items():
        if col_name not in columns:
            conn.execute(f"ALTER TABLE url_scans ADD COLUMN {col_name} {col_type}")

    conn.commit()
    conn.close()
