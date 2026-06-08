"""
Application settings loaded from environment variables.
"""

import os
from pathlib import Path

# Base directory (project root)
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Default configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"

    # Session — keep user logged in across browser restarts (optional)
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 days
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    APP_NAME = os.getenv("APP_NAME", "Phishing URL Detection System")

    # Database
    DATABASE_PATH = os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "database" / "phishing_security.db"),
    )

    # ML model paths
    MODEL_PATH = os.getenv(
        "MODEL_PATH",
        str(BASE_DIR / "data" / "models" / "phishing_model.joblib"),
    )
    SCALER_PATH = os.getenv(
        "SCALER_PATH",
        str(BASE_DIR / "data" / "models" / "scaler.joblib"),
    )
    MODEL_METADATA_PATH = os.getenv(
        "MODEL_METADATA_PATH",
        str(BASE_DIR / "data" / "models" / "model_comparison_report.json"),
    )
