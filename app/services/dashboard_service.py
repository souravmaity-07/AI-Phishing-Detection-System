"""
Dashboard statistics, charts data, and recent activity.
"""

from datetime import datetime, timedelta

from database.repositories.scan_repository import ScanRepository
from database.repositories.email_repository import EmailRepository


class DashboardService:
    def __init__(self):
        self.scan_repo = ScanRepository()
        self.email_repo = EmailRepository()

    def get_user_stats(self, user_id: int) -> dict:
        scans = self.scan_repo.count_by_user(user_id)
        emails = self.email_repo.count_by_user(user_id)
        phishing = self.scan_repo.count_phishing_by_user(user_id)
        return {
            "total_scans": scans,
            "total_email_analyses": emails,
            "phishing_detected": phishing,
            "safe_scans": max(0, scans - phishing),
        }

    def get_recent_activity(self, user_id: int, limit: int = 10) -> list:
        return self.scan_repo.get_recent_mixed(user_id, limit=limit)

    def get_chart_data(self, user_id: int) -> dict:
        """
        Data for Chart.js on the dashboard (pie, bar, line).
        """
        stats = self.get_user_stats(user_id)
        risk_scores = self.scan_repo.get_risk_scores_recent(user_id, limit=8)
        scans_by_day = self.scan_repo.get_scans_by_day(user_id, days=7)

        # Build last 7 day labels with zero-filled counts
        line_labels = []
        line_values = []
        for i in range(6, -1, -1):
            day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            short_label = datetime.strptime(day, "%Y-%m-%d").strftime("%a")
            line_labels.append(short_label)
            line_values.append(scans_by_day.get(day, 0))

        # Bar chart labels for recent scans
        bar_labels = [f"Scan {i + 1}" for i in range(len(risk_scores))]

        return {
            "pie": {
                "labels": ["Safe", "Phishing"],
                "values": [stats["safe_scans"], stats["phishing_detected"]],
            },
            "bar": {
                "labels": bar_labels if bar_labels else ["No data"],
                "values": risk_scores if risk_scores else [0],
            },
            "line": {
                "labels": line_labels,
                "values": line_values,
            },
        }
