
import base64
import json
import os
import time

from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "images"
RUNS_FILE = PROJECT_ROOT / "runs.jsonl"

MODEL_ID = "@cf/black-forest-labs/flux-2-klein-4b"

API_BASE = "https://api.cloudflare.com/client/v4/accounts"

TEST_PROMPT = (
    "A quiet cinematic scene of an old wooden table beside "
    "a rain-streaked window, a single warm lamp illuminating "
    "an open handwritten letter, realistic photography, "
    "soft cinematic lighting, detailed textures."
)

WIDTH = 768
HEIGHT = 1024


# --------------------------------------------------
# Utilities
# --------------------------------------------------

def log_run(record):
    """Append one experiment record to runs.jsonl."""

    with RUNS_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def get_image_extension(image_bytes):
    """Identify the generated image format using its signature."""

    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"

    if image_bytes.startswith(b"\xff\xd8\xff"):
        return ".jpg"

    if image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP":
        return ".webp"

    raise ValueError("The API response did not contain a recognized image.")


# --------------------------------------------------
# FLUX image generation
# --------------------------------------------------

def generate_test_image():

    load_dotenv(PROJECT_ROOT / ".env")

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    if not account_id or not api_token:
        raise RuntimeError(
            "Missing Cloudflare credentials. Check your .env file."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    endpoint = f"{API_BASE}/{account_id}/ai/run/{MODEL_ID}"

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    form_data = {
        "prompt": (None, TEST_PROMPT),
        "width": (None, str(WIDTH)),
        "height": (None, str(HEIGHT)),
    }

    start_time = time.perf_counter()

    try:
        response = requests.post(
            endpoint,
            headers=headers,
            files=form_data,
            timeout=300,
        )

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("success"):
            raise RuntimeError("Cloudflare reported an unsuccessful run.")

        image_base64 = result.get("result", {}).get("image")

        if not image_base64:
            raise ValueError("No generated image was found in the response.")

        image_bytes = base64.b64decode(
            image_base64,
            validate=True
        )

        extension = get_image_extension(image_bytes)

        output_path = (
            OUTPUT_DIR / f"cloudflare_smoke_test{extension}"
        )

        output_path.write_bytes(image_bytes)

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "provider": "cloudflare_workers_ai",
            "model": MODEL_ID,
            "task": "text_to_image_smoke_test",
            "status": "success",
            "latency_ms": latency_ms,
            "width": WIDTH,
            "height": HEIGHT,
            "output": str(output_path.relative_to(PROJECT_ROOT)),
        }

        log_run(record)

        print("\nFLUX smoke test successful!")
        print(f"Latency: {latency_ms} ms")
        print(f"Image saved: {output_path}")
        print(f"Image size: {len(image_bytes):,} bytes")

    except Exception as error:

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "provider": "cloudflare_workers_ai",
            "model": MODEL_ID,
            "task": "text_to_image_smoke_test",
            "status": "failure",
            "latency_ms": latency_ms,
            "error_type": type(error).__name__,
            "error": str(error)[:500],
        }

        log_run(record)

        print("\nFLUX smoke test failed.")
        print(f"Error type: {type(error).__name__}")
        print(f"Error: {error}")

        raise


if __name__ == "__main__":
    generate_test_image()
