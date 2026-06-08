"""
Scan Service — business logic for URL phishing detection.

Flow:
    1. Validate URL
    2. Call ml/predictor.py (PhishingPredictor)
    3. Save result to SQLite via ScanRepository
    4. Return formatted response for web UI / API
"""

from ml.predictor import PhishingPredictor
from app.utils.validators import is_valid_url
from database.repositories.scan_repository import ScanRepository


class ScanService:
    """
    Handles URL scanning. Keeps routes thin — all logic is here.
    """

    def __init__(self):
        # Load ML model once when service is created
        self.predictor = PhishingPredictor()
        self.repository = ScanRepository()

    def scan_url(self, url: str, user_id: int | None = None) -> dict:
        """
        Scan a URL and optionally save to user's history.

        Args:
            url: URL string from the form or API
            user_id: Logged-in user id (from Flask session)

        Returns:
            dict with success flag and prediction details
        """
        url = (url or "").strip()

        if not url:
            return {"success": False, "message": "Please enter a URL."}

        if not is_valid_url(url):
            return {"success": False, "message": "Invalid URL format. Example: https://example.com"}

        prediction = self.predictor.predict_url(url)

        scan_id = None
        if user_id:
            scan_id = self.repository.save_scan(
                user_id=user_id,
                url=url,
                label=prediction["label"],
                confidence=float(prediction["confidence"]),
                risk_score=float(prediction.get("risk_score", 0)),
                risk_level=prediction.get("risk_level", "low"),
                phishing_probability=float(
                    prediction.get("phishing_probability", 0)
                ),
                features_json=prediction.get("features_summary"),
            )

        return self._format_response(url, prediction, scan_id)

    def get_user_history(self, user_id: int, limit: int = 50) -> list:
        """Return past scans for the history page."""
        if not user_id:
            return []
        return self.repository.get_by_user(user_id, limit=limit)

    def get_scan_detail(self, scan_id: int, user_id: int) -> dict | None:
        """Get one scan record by id."""
        row = self.repository.get_by_id(scan_id, user_id)
        if not row:
            return None
        label = row["label"]
        conf = float(row["confidence"])
        confidence_pct = round(conf * 100, 2) if conf <= 1 else round(conf, 2)

        phish_prob = float(row.get("phishing_probability") or 0)
        phishing_pct = round(phish_prob * 100, 2) if phish_prob <= 1 else round(phish_prob, 2)

        risk_score = float(row.get("risk_score") or phishing_pct)

        return {
            "success": True,
            "scan_id": row["id"],
            "url": row["url"],
            "label": label,
            "confidence": confidence_pct,
            "risk_score": risk_score,
            "risk_level": row.get("risk_level", "low"),
            "phishing_probability": phishing_pct,
            "safe_probability": round(max(0, 100 - phishing_pct), 2),
            "scanned_at": row["scanned_at"],
            "message": (
                "Warning: This URL was flagged as phishing."
                if label == "phishing"
                else "This URL was classified as safe."
            ),
            "details": [],
        }

    def _format_response(self, url: str, prediction: dict, scan_id: int | None) -> dict:
        """
        Convert predictor output into a consistent API/UI format.
        Percentages are rounded for display.
        """
        label = prediction["label"]
        is_phishing = label == "phishing"

        return {
            "success": True,
            "scan_id": scan_id,
            "url": url,
            "label": label,
            "is_phishing": is_phishing,
            "confidence": round(float(prediction["confidence"]) * 100, 2),
            "risk_score": float(prediction.get("risk_score", 0)),
            "risk_level": prediction.get("risk_level", "low"),
            "phishing_probability": round(
                float(prediction.get("phishing_probability", 0)) * 100, 2
            ),
            "safe_probability": round(
                float(prediction.get("safe_probability", 0)) * 100, 2
            ),
            "model_name": prediction.get("model_name", "ML Model"),
            "details": prediction.get("details", []),
            "message": (
                "Warning: This URL appears to be a phishing link!"
                if is_phishing
                else "This URL appears to be safe."
            ),
        }
