"""
Scan Repository — SQLite operations for URL scan history.

Repository pattern: all SQL for url_scans table lives here.
Routes and services never write raw SQL directly.
"""

import json
from database.db import get_connection


class ScanRepository:
    """Save and retrieve URL scan records from the database."""

    def save_scan(
        self,
        user_id,
        url: str,
        label: str,
        confidence: float,
        risk_score: float = 0,
        risk_level: str = "low",
        phishing_probability: float = 0,
        features_json: dict | None = None,
    ) -> int:
        """
        Insert a new scan result into url_scans table.

        Returns:
            scan_id (integer primary key of the new row)
        """
        conn = get_connection()
        cursor = conn.execute(
            """
            INSERT INTO url_scans (
                user_id, url, label, confidence,
                risk_score, risk_level, phishing_probability, features_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                url,
                label,
                confidence,
                risk_score,
                risk_level,
                phishing_probability,
                json.dumps(features_json or {}),
            ),
        )
        conn.commit()
        scan_id = cursor.lastrowid
        conn.close()
        return scan_id

    def get_by_user(self, user_id: int, limit: int = 50) -> list:
        """Get scan history for one user, newest first."""
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT id, url, label, confidence, risk_score, risk_level,
                   phishing_probability, scanned_at
            FROM url_scans
            WHERE user_id = ?
            ORDER BY scanned_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_by_id(self, scan_id: int, user_id: int) -> dict | None:
        """Get a single scan (only if it belongs to the user)."""
        conn = get_connection()
        row = conn.execute(
            """
            SELECT * FROM url_scans
            WHERE id = ? AND user_id = ?
            """,
            (scan_id, user_id),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def count_by_user(self, user_id: int) -> int:
        conn = get_connection()
        count = conn.execute(
            "SELECT COUNT(*) AS c FROM url_scans WHERE user_id = ?",
            (user_id,),
        ).fetchone()["c"]
        conn.close()
        return count

    def count_phishing_by_user(self, user_id: int) -> int:
        conn = get_connection()
        count = conn.execute(
            """
            SELECT COUNT(*) AS c FROM url_scans
            WHERE user_id = ? AND label = 'phishing'
            """,
            (user_id,),
        ).fetchone()["c"]
        conn.close()
        return count

    def get_recent_mixed(self, user_id: int, limit: int = 10) -> list:
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT id, url AS title, label, risk_score, scanned_at AS created_at,
                   'url_scan' AS type
            FROM url_scans
            WHERE user_id = ?
            ORDER BY scanned_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_risk_scores_recent(self, user_id: int, limit: int = 8) -> list:
        """Recent risk scores for bar chart."""
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT risk_score FROM url_scans
            WHERE user_id = ? ORDER BY scanned_at DESC LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        conn.close()
        scores = []
        for row in rows:
            score = float(row["risk_score"] or 0)
            if score <= 1:
                score *= 100
            scores.append(round(score, 1))
        return list(reversed(scores))

    def get_scans_by_day(self, user_id: int, days: int = 7) -> dict:
        """Count scans per day for line chart."""
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT DATE(scanned_at) AS day, COUNT(*) AS count
            FROM url_scans
            WHERE user_id = ?
              AND scanned_at >= DATE('now', ?)
            GROUP BY DATE(scanned_at)
            ORDER BY day ASC
            """,
            (user_id, f"-{days} days"),
        ).fetchall()
        conn.close()
        return {row["day"]: row["count"] for row in rows}
