"""
Rice Disease AI — Flask Application Entry Point.

Serves the static frontend and exposes a RESTful API for disease detection.
"""

from __future__ import annotations

import io
import logging
import os
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from config import config
from dss.recommender import build_report
from roboflow_client import roboflow_client

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG if config.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

FRONTEND_DIR = Path(__file__).parent / "frontend"


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIR),
        static_url_path="",
    )

    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH

    # Enable CORS for all API routes
    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})

    # ── Static frontend ────────────────────────────────────────────────────

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_frontend(path: str):
        """Serve the React/HTML frontend; fall back to index.html for SPA routing."""
        target = FRONTEND_DIR / path
        if path and target.exists():
            return send_from_directory(str(FRONTEND_DIR), path)
        return send_from_directory(str(FRONTEND_DIR), "index.html")

    # ── Health check ───────────────────────────────────────────────────────

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify(
            {
                "status": "ok",
                "service": "Rice Disease AI",
                "model": config.ROBOFLOW_MODEL_ID,
                "api_key_configured": bool(config.ROBOFLOW_API_KEY),
            }
        )

    # ── Disease detection ──────────────────────────────────────────────────

    @app.route("/api/detect", methods=["POST"])
    def detect():
        """
        POST /api/detect
        Accepts: multipart/form-data with field 'image' (file upload)
                 OR application/json with field 'image_url' (URL)

        Returns JSON:
        {
            "status": "disease_detected" | "healthy" | "no_detection" | "error",
            "detections": [...],
            "summary": "..."
        }
        """
        # ── Resolve image bytes ────────────────────────────────────────────
        image_bytes: bytes | None = None

        if "image" in request.files:
            file = request.files["image"]
            if file.filename == "":
                return jsonify({"status": "error", "message": "No file selected."}), 400

            ext = (file.filename or "").rsplit(".", 1)[-1].lower()
            if ext not in config.ALLOWED_EXTENSIONS:
                return (
                    jsonify(
                        {
                            "status": "error",
                            "message": f"Unsupported file type '.{ext}'. Allowed: {', '.join(config.ALLOWED_EXTENSIONS)}",
                        }
                    ),
                    415,
                )

            image_bytes = file.read()

        elif request.is_json and request.json.get("image_url"):
            import requests as req_lib

            url = request.json["image_url"]
            try:
                resp = req_lib.get(url, timeout=15)
                resp.raise_for_status()
                image_bytes = resp.content
            except Exception as exc:
                return (
                    jsonify({"status": "error", "message": f"Failed to fetch image URL: {exc}"}),
                    400,
                )
        else:
            return (
                jsonify(
                    {
                        "status": "error",
                        "message": "Provide an image file (field 'image') or JSON with 'image_url'.",
                    }
                ),
                400,
            )

        # ── Run inference ──────────────────────────────────────────────────
        try:
            predictions = roboflow_client.predict(image_bytes)
        except RuntimeError as exc:
            logger.error("Inference error: %s", exc)
            return jsonify({"status": "error", "message": str(exc)}), 502

        # ── Build report ───────────────────────────────────────────────────
        report = build_report(predictions)
        return jsonify(report), 200

    # ── Model info ─────────────────────────────────────────────────────────

    @app.route("/api/model-info", methods=["GET"])
    def model_info():
        return jsonify(
            {
                "model_id": config.ROBOFLOW_MODEL_ID,
                "confidence_threshold": config.CONFIDENCE_THRESHOLD,
                "overlap_threshold": config.OVERLAP_THRESHOLD,
                "supported_diseases": [
                    "Bacterial Leaf Blight",
                    "Rice Blast",
                    "Brown Spot",
                    "Sheath Blight",
                    "Tungro",
                    "Healthy",
                ],
            }
        )

    # ── Error handlers ─────────────────────────────────────────────────────

    @app.errorhandler(413)
    def too_large(e):
        return (
            jsonify(
                {
                    "status": "error",
                    "message": f"File too large. Maximum size is {config.MAX_CONTENT_LENGTH // (1024 * 1024)} MB.",
                }
            ),
            413,
        )

    @app.errorhandler(404)
    def not_found(e):
        # For API routes return JSON; for others serve the SPA
        if request.path.startswith("/api/"):
            return jsonify({"status": "error", "message": "Endpoint not found."}), 404
        return send_from_directory(str(FRONTEND_DIR), "index.html")

    @app.errorhandler(500)
    def server_error(e):
        logger.exception("Unhandled server error")
        return jsonify({"status": "error", "message": "Internal server error."}), 500

    return app


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

app = create_app()

if __name__ == "__main__":
    logger.info(
        "Starting Rice Disease AI on %s:%s (debug=%s)",
        config.HOST,
        config.PORT,
        config.DEBUG,
    )
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
