"""
Phishing URL Predictor
----------------------
Loads phishing_model.joblib, extracts URL features, and classifies
each URL as phishing or safe with a confidence score.

Usage:
    from ml.predictor import PhishingPredictor

    predictor = PhishingPredictor()
    result = predictor.predict_url("https://example.com/login")
    # result["label"]       -> "phishing" | "safe"
    # result["confidence"]  -> 0.0 to 1.0
"""

from pathlib import Path
import json

import joblib
import numpy as np

from config.settings import Config
from ml.feature_extractor import URLFeatureExtractor


class PhishingPredictor:
    """Predict phishing vs safe URLs using the trained joblib model."""

    LABEL_SAFE = 0
    LABEL_PHISHING = 1

    def __init__(self):
        self.extractor = URLFeatureExtractor()
        self.model = None
        self.scaler = None
        self.model_name = "Unknown"
        self.feature_names: list[str] = []
        self._load_model()

    def _load_model(self) -> None:
        """Load phishing_model.joblib, scaler, and feature metadata."""
        model_path = Path(Config.MODEL_PATH)
        if model_path.exists():
            self.model = joblib.load(model_path)
        else:
            print(
                f"[Predictor] Model not found: {model_path}. "
                "Train with: python scripts/compare_models.py"
            )

        scaler_path = Path(Config.SCALER_PATH)
        if scaler_path.exists():
            self.scaler = joblib.load(scaler_path)

        meta_path = Path(Config.MODEL_METADATA_PATH)
        if meta_path.exists():
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            self.model_name = meta.get("best_model", self.model_name)
            self.feature_names = meta.get("feature_names", [])

    def predict_url(self, url: str) -> dict:
        """
        Extract features from a URL and return prediction + confidence.

        Returns:
            label: "phishing" | "safe"
            confidence: probability of the predicted class (0.0–1.0)
            phishing_probability, safe_probability, risk_score, risk_level
        """
        features = self.extractor.extract(url)
        result = self.predict(features)
        result["url"] = url
        result["features_summary"] = features
        result["model_name"] = self.model_name
        result["details"] = self._explain(features, result["label"])
        return result

    def predict(self, features: dict) -> dict:
        """Predict from a feature dict produced by URLFeatureExtractor."""
        vector = self._to_vector(features)

        if self.model is not None:
            return self._predict_ml(vector)

        return self._predict_fallback(features)

    def _to_vector(self, features: dict) -> np.ndarray:
        """Build (1, n_features) array in the same order as training."""
        keys = self.feature_names or sorted(features.keys())
        return np.array([[features[k] for k in keys]])

    def _predict_ml(self, feature_vector: np.ndarray) -> dict:
        """Run sklearn model on scaled features."""
        X = self.scaler.transform(feature_vector) if self.scaler else feature_vector

        prediction = int(self.model.predict(X)[0])
        proba = self.model.predict_proba(X)[0]

        safe_prob = float(proba[self.LABEL_SAFE])
        phishing_prob = float(proba[self.LABEL_PHISHING])

        label = "phishing" if prediction == self.LABEL_PHISHING else "safe"
        confidence = phishing_prob if label == "phishing" else safe_prob
        risk_score = round(phishing_prob * 100, 2)

        return {
            "label": label,
            "prediction": prediction,
            "confidence": round(confidence, 4),
            "safe_probability": round(safe_prob, 4),
            "phishing_probability": round(phishing_prob, 4),
            "risk_score": risk_score,
            "risk_level": self._risk_level(risk_score, label),
        }

    def _predict_fallback(self, features: dict) -> dict:
        """Rule-based prediction when the joblib model is missing."""
        score = 0.0
        if features.get("has_ip"):
            score += 0.30
        if features.get("suspicious_keyword_count", 0) >= 2:
            score += 0.25
        if features.get("is_shortened"):
            score += 0.20
        if features.get("url_length", 0) > 75:
            score += 0.15
        if not features.get("has_https"):
            score += 0.10

        phishing_prob = min(1.0, score)
        safe_prob = 1.0 - phishing_prob
        label = "phishing" if phishing_prob >= 0.5 else "safe"
        confidence = phishing_prob if label == "phishing" else safe_prob
        risk_score = round(phishing_prob * 100, 2)

        return {
            "label": label,
            "prediction": self.LABEL_PHISHING if label == "phishing" else self.LABEL_SAFE,
            "confidence": round(confidence, 4),
            "safe_probability": round(safe_prob, 4),
            "phishing_probability": round(phishing_prob, 4),
            "risk_score": risk_score,
            "risk_level": self._risk_level(risk_score, label),
            "fallback_mode": True,
        }

    @staticmethod
    def _risk_level(risk_score: float, label: str) -> str:
        if label == "safe" and risk_score < 30:
            return "low"
        if risk_score >= 70:
            return "high"
        if risk_score >= 40:
            return "medium"
        return "low"

    @staticmethod
    def _explain(features: dict, label: str) -> list[str]:
        reasons = []
        if features.get("has_ip"):
            reasons.append("URL uses an IP address instead of a domain name.")
        if features.get("suspicious_keyword_count", 0) > 0:
            reasons.append("URL contains suspicious words (login, verify, bank, etc.).")
        if features.get("is_shortened"):
            reasons.append("URL may use a link shortener.")
        if not features.get("has_https"):
            reasons.append("URL does not use HTTPS.")
        if not reasons:
            reasons.append(
                "No major suspicious patterns found."
                if label == "safe"
                else "ML model flagged this URL as phishing."
            )
        return reasons


if __name__ == "__main__":
    predictor = PhishingPredictor()
    for test_url in [
        "https://www.google.com",
        "http://192.168.0.1/bank/login-verify",
        "https://paypal-secure-update.xyz/signin",
    ]:
        r = predictor.predict_url(test_url)
        print(f"\nURL: {test_url}")
        print(f"  Label:      {r['label'].upper()}")
        print(f"  Confidence: {r['confidence'] * 100:.1f}%")
        print(f"  Risk:       {r['risk_score']}% ({r['risk_level']})")
