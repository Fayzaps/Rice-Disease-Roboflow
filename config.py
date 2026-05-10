"""
Application configuration module.
Reads settings from environment variables with sensible defaults.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Flask ──────────────────────────────────────────────────────────────
    SECRET_KEY: str = os.getenv("SECRET_KEY", "rice-disease-secret-key-change-in-prod")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8080"))

    # ── CORS ───────────────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")

    # ── Roboflow ───────────────────────────────────────────────────────────
    ROBOFLOW_API_KEY: str = os.getenv("ROBOFLOW_API_KEY", "")
    ROBOFLOW_MODEL_ID: str = os.getenv(
        "ROBOFLOW_MODEL_ID", "rice-disease-detection-uoqkb/1"
    )
    ROBOFLOW_API_URL: str = os.getenv(
        "ROBOFLOW_API_URL", "https://detect.roboflow.com"
    )

    # ── Upload limits ──────────────────────────────────────────────────────
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_UPLOAD_MB", "16")) * 1024 * 1024
    ALLOWED_EXTENSIONS: set[str] = {"png", "jpg", "jpeg", "webp", "bmp"}

    # ── Inference thresholds ───────────────────────────────────────────────
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.40"))
    OVERLAP_THRESHOLD: float = float(os.getenv("OVERLAP_THRESHOLD", "0.30"))


config = Config()
