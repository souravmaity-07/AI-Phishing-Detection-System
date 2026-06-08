"""
User Repository — SQLite operations for authentication.

All SQL for the users table is handled here (Repository pattern).
"""

import sqlite3
from database.db import get_connection


class UserRepository:
    """Create and find user accounts in SQLite."""

    def create_user(self, name: str, email: str, password_hash: str, role: str = "user") -> int | None:
        """
        Insert a new user. Returns user id or None if email already exists.
        """
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO users (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, email.lower(), password_hash, role),
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # UNIQUE constraint failed on email
            return None
        finally:
            conn.close()

    def find_by_email(self, email: str) -> dict | None:
        """Find one user by email address."""
        conn = get_connection()
        row = conn.execute(
            """
            SELECT id, name, email, password_hash, role, created_at
            FROM users WHERE email = ?
            """,
            (email.lower(),),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def find_by_id(self, user_id: int) -> dict | None:
        conn = get_connection()
        row = conn.execute(
            "SELECT id, name, email, role, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def email_exists(self, email: str) -> bool:
        conn = get_connection()
        row = conn.execute(
            "SELECT 1 FROM users WHERE email = ? LIMIT 1",
            (email.lower(),),
        ).fetchone()
        conn.close()
        return row is not None

    def log_activity(self, user_id: int | None, action: str, details: str = "") -> None:
        """Record login, register, logout events in activity_logs table."""
        conn = get_connection()
        conn.execute(
            "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
            (user_id, action, details),
        )
        conn.commit()
        conn.close()
