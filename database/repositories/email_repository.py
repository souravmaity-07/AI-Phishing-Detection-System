"""Email analysis database operations."""

from database.db import get_connection


class EmailRepository:
    def save_analysis(
        self,
        user_id,
        subject: str,
        sender: str,
        risk_score: float,
        link_count: int,
        suspicious_count: int,
    ) -> int:
        conn = get_connection()
        cur = conn.execute(
            """INSERT INTO email_analyses
               (user_id, subject, sender, risk_score, link_count, suspicious_count)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, subject, sender, risk_score, link_count, suspicious_count),
        )
        conn.commit()
        analysis_id = cur.lastrowid
        conn.close()
        return analysis_id

    def get_by_user(self, user_id: int, limit: int = 50) -> list:
        conn = get_connection()
        rows = conn.execute(
            """SELECT * FROM email_analyses WHERE user_id = ?
               ORDER BY analyzed_at DESC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def count_by_user(self, user_id: int) -> int:
        conn = get_connection()
        c = conn.execute(
            "SELECT COUNT(*) AS c FROM email_analyses WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        conn.close()
        return c
