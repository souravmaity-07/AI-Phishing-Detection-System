"""
Extract numerical features from a URL for ML prediction.
Beginner-friendly: each feature has a clear security meaning.
"""

from urllib.parse import urlparse
import re

try:
    import tldextract
except ImportError:
    tldextract = None


class URLFeatureExtractor:
    """Convert URL string into a feature dictionary."""

    SUSPICIOUS_KEYWORDS = [
        "login", "verify", "secure", "account", "update", "bank",
        "password", "confirm", "wallet", "paypal",
    ]

    def extract(self, url: str) -> dict:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        parsed = urlparse(url)
        hostname = parsed.netloc.lower()
        path = (parsed.path or "").lower()
        full = url.lower()

        return {
            "url_length": len(url),
            "hostname_length": len(hostname),
            "path_length": len(path),
            "num_dots": url.count("."),
            "num_hyphens": url.count("-"),
            "num_slashes": url.count("/"),
            "num_digits": sum(c.isdigit() for c in url),
            "has_https": 1 if parsed.scheme == "https" else 0,
            "has_ip": 1 if self._is_ip(hostname) else 0,
            "has_at_symbol": 1 if "@" in url else 0,
            "has_port": 1 if ":" in hostname.split("@")[-1] else 0,
            "subdomain_count": self._subdomain_count(hostname),
            "suspicious_keyword_count": sum(
                1 for kw in self.SUSPICIOUS_KEYWORDS if kw in full
            ),
            "is_shortened": 1 if self._is_shortener(hostname) else 0,
        }

    def _is_ip(self, hostname: str) -> bool:
        return bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname.split(":")[0]))

    def _subdomain_count(self, hostname: str) -> int:
        if tldextract:
            ext = tldextract.extract(hostname)
            if ext.subdomain:
                return len(ext.subdomain.split("."))
        return hostname.count(".") - 1

    def _is_shortener(self, hostname: str) -> bool:
        shorteners = ["bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly"]
        return any(s in hostname for s in shorteners)

    def to_feature_vector(self, features: dict) -> list:
        """Ordered list for sklearn model input."""
        keys = sorted(features.keys())
        return [features[k] for k in keys]
