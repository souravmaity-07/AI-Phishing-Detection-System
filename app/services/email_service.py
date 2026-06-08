"""
Email Service — orchestrates email phishing analysis.

Flow:
    1. EmailPhishingAnalyzer  → keywords, fake login, sender checks
    2. PhishingPredictor      → scan URLs found in email body
    3. EmailRepository        → save result to SQLite
"""

import re

from app.analyzers.email_phishing_analyzer import EmailPhishingAnalyzer
from ml.predictor import PhishingPredictor
from database.repositories.email_repository import EmailRepository


class EmailService:
    """Analyze emails for phishing risk and store history."""

    URL_PATTERN = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)

    def __init__(self):
        self.text_analyzer = EmailPhishingAnalyzer()
        self.url_predictor = PhishingPredictor()
        self.repo = EmailRepository()

    def analyze(
        self,
        subject: str,
        body: str,
        sender: str,
        user_id: int | None = None,
    ) -> dict:
        """
        Full email analysis: text keywords + URL ML scanning.

        Returns JSON-friendly dict for the web UI.
        """
        subject = (subject or "").strip()
        body = (body or "").strip()
        sender = (sender or "").strip()

        if not subject and not body:
            return {
                "success": False,
                "message": "Please enter email subject or body text.",
            }

        text_result = self.text_analyzer.analyze(subject, body, sender)

        links = self.URL_PATTERN.findall(body)
        link_results = self._scan_links(links)

        suspicious_links = [r for r in link_results if r["label"] == "phishing"]

        combined = self.text_analyzer.combine_with_url_risk(
            text_result,
            suspicious_link_count=len(suspicious_links),
            total_links=len(links),
        )

        risk_score = combined["risk_score"]
        risk_level = combined["risk_level"]

        analysis_id = None
        if user_id:
            analysis_id = self.repo.save_analysis(
                user_id=user_id,
                subject=subject,
                sender=sender,
                risk_score=risk_score,
                link_count=len(links),
                suspicious_count=len(suspicious_links),
            )

        return {
            "success": True,
            "analysis_id": analysis_id,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "links_found": len(links),
            "suspicious_links": len(suspicious_links),
            "link_results": link_results,
            # Keyword analysis results
            "suspicious_keywords": combined["suspicious_keywords"],
            "fake_login_keywords": combined["fake_login_keywords"],
            "sender_issues": combined["sender_issues"],
            "score_breakdown": combined["breakdown"],
            "details": combined["details"] + self._url_details(link_results),
            "tips": self._security_tips(risk_level, combined),
            "message": self._result_message(risk_level),
        }

    def _scan_links(self, links: list, max_links: int = 10) -> list:
        """Scan each URL in the email using predictor.py."""
        results = []
        for link in links[:max_links]:
            prediction = self.url_predictor.predict_url(link)
            results.append({
                "url": link,
                "label": prediction["label"],
                "confidence": round(prediction["confidence"] * 100, 1),
                "risk_score": prediction.get("risk_score", 0),
            })
        return results

    def _url_details(self, link_results: list) -> list:
        """Extra detail lines for phishing URLs."""
        extras = []
        for r in link_results:
            if r["label"] == "phishing":
                extras.append(f"Malicious link detected: {r['url'][:60]}...")
        return extras

    def _result_message(self, risk_level: str) -> str:
        messages = {
            "high": "High phishing risk — do not click links or reply.",
            "medium": "Medium risk — verify sender before taking action.",
            "low": "Low risk — still exercise caution with unknown emails.",
        }
        return messages.get(risk_level, "Analysis complete.")

    def _security_tips(self, risk_level: str, combined: dict) -> list:
        """Safety advice shown to the user."""
        tips = [
            "Never share passwords via email.",
            "Contact companies using official websites, not email links.",
        ]
        if combined.get("fake_login_keywords"):
            tips.append(
                "This email asks for login/credentials — likely a phishing attempt."
            )
        if combined.get("suspicious_keywords"):
            tips.append("Urgent or threatening language is a common phishing tactic.")
        if risk_level == "high":
            tips.append("Delete this email and report it to your IT/security team.")
        return tips

    def get_user_history(self, user_id: int, limit: int = 50) -> list:
        return self.repo.get_by_user(user_id, limit=limit)
