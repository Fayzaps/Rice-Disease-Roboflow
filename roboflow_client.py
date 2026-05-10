"""
Roboflow inference client.

Sends an image to the Roboflow hosted inference API and returns
a normalised list of prediction dictionaries.
"""

from __future__ import annotations

import base64
import io
import logging
from typing import Any

import requests
from PIL import Image

from config import config

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _encode_image(image_bytes: bytes, max_side: int = 640) -> str:
    """
    Resize the image so its longest side is at most *max_side* pixels,
    then return a base-64 encoded JPEG string (no data-URI prefix).
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    w, h = img.size
    if max(w, h) > max_side:
        scale = max_side / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _parse_predictions(raw: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Normalise the Roboflow response into a flat list of predictions.

    Each item contains:
        class_name  – disease label
        confidence  – float 0-1
        bbox        – {x, y, width, height} in pixels (centre-based)
    """
    predictions: list[dict[str, Any]] = []

    for pred in raw.get("predictions", []):
        predictions.append(
            {
                "class_name": pred.get("class", "Unknown"),
                "confidence": round(float(pred.get("confidence", 0.0)), 4),
                "bbox": {
                    "x": pred.get("x", 0),
                    "y": pred.get("y", 0),
                    "width": pred.get("width", 0),
                    "height": pred.get("height", 0),
                },
            }
        )

    # Sort by confidence descending
    predictions.sort(key=lambda p: p["confidence"], reverse=True)
    return predictions


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class RoboflowClient:
    """Thin wrapper around the Roboflow object-detection REST endpoint."""

    def __init__(self) -> None:
        if not config.ROBOFLOW_API_KEY:
            logger.warning(
                "ROBOFLOW_API_KEY is not set — inference calls will fail."
            )

        self.api_key = config.ROBOFLOW_API_KEY
        self.model_id = config.ROBOFLOW_MODEL_ID
        self.api_url = config.ROBOFLOW_API_URL.rstrip("/")
        self.confidence = config.CONFIDENCE_THRESHOLD
        self.overlap = config.OVERLAP_THRESHOLD

    # ------------------------------------------------------------------
    def predict(self, image_bytes: bytes) -> list[dict[str, Any]]:
        """
        Run inference on *image_bytes* and return normalised predictions.

        Raises:
            RuntimeError – if the API key is missing or the request fails.
        """
        if not self.api_key:
            raise RuntimeError(
                "ROBOFLOW_API_KEY environment variable is not configured."
            )

        encoded = _encode_image(image_bytes)

        url = f"{self.api_url}/{self.model_id}"
        params = {
            "api_key": self.api_key,
            "confidence": int(self.confidence * 100),
            "overlap": int(self.overlap * 100),
        }

        try:
            response = requests.post(
                url,
                params=params,
                data=encoded,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30,
            )
            response.raise_for_status()
        except requests.exceptions.Timeout:
            raise RuntimeError("Roboflow API request timed out after 30 s.")
        except requests.exceptions.HTTPError as exc:
            raise RuntimeError(
                f"Roboflow API returned HTTP {exc.response.status_code}: "
                f"{exc.response.text[:200]}"
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"Roboflow API request failed: {exc}") from exc

        raw = response.json()
        logger.debug("Roboflow raw response: %s", raw)
        return _parse_predictions(raw)


# Module-level singleton
roboflow_client = RoboflowClient()
