"""Admin operations: users list, system stats, activity logs."""

from database.db import get_connection


class AdminService:
    def get_system_overview(self) -> dict:
        conn = get_connection()
        users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        scans = conn.execute("SELECT COUNT(*) AS c FROM url_scans").fetchone()["c"]
        phishing = conn.execute(
            "SELECT COUNT(*) AS c FROM url_scans WHERE label = 'phishing'"
        ).fetchone()["c"]
        emails = conn.execute("SELECT COUNT(*) AS c FROM email_analyses").fetchone()["c"]
        conn.close()
        return {
            "total_users": users,
            "total_scans": scans,
            "phishing_detected": phishing,
            "total_email_analyses": emails,
        }

    def list_users(self) -> list:
        conn = get_connection()
        rows = conn.execute(
            "SELECT id, name, email, role, created_at FROM users ORDER BY id"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_activity_logs(self, limit: int = 100) -> list:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM activity_logs ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
