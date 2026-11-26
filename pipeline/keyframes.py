
import base64
import hashlib
import json
import os
import time

from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv
from typing import Any

from .logging_utils import record_model_attempt
from .retry import run_with_retries
from .stage import StageResult, stage_result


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


def run_keyframes(
    storyboard: dict[str, Any],
    project_root: Path,
    *,
    shot_ids: list[str] | None = None,
    force: bool = False,
) -> StageResult:
    """Generate storyboard keyframes, skipping valid existing images by default."""
    project_root = Path(project_root).resolve()
    output_dir = project_root / "outputs" / "images"
    runs_file = project_root / "runs.jsonl"

    shots = storyboard.get("shots")
    if not isinstance(shots, list):
        raise ValueError("Storyboard must contain a shots list.")

    if shot_ids is None:
        selected = os.getenv("KEYFRAME_SHOT_IDS")
        shot_ids = [item.strip() for item in selected.split(",") if item.strip()] if selected else None
    requested = set(shot_ids) if shot_ids is not None else None
    known_ids = {shot.get("id") for shot in shots}
    if requested is not None:
        unknown = requested - known_ids
        if unknown:
            raise ValueError(f"Shot IDs not present in storyboard: {', '.join(sorted(unknown))}")
        shots = [shot for shot in shots if shot.get("id") in requested]

    load_dotenv(dotenv_path=project_root / ".env")
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")
    if not account_id or not api_token:
        raise RuntimeError(
            f"CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are required in {project_root / '.env'}."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []
    for shot in shots:
        shot_id = shot.get("id")
        prompt = shot.get("image_prompt")
        if not isinstance(shot_id, str) or not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"Shot is missing a valid id or image_prompt: {shot_id!r}")

        existing = _existing_image(output_dir, shot_id)
        if existing is not None and not force:
            print(f"SKIP: {shot_id} already has a valid image: {existing.name}")
            generated.append(existing)
            continue

        extension_holder: dict[str, str] = {}
        prompt_hash = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        parameters = {
            "prompt_sha256": prompt_hash,
            "width": WIDTH,
            "height": HEIGHT,
            "output": str((output_dir / f"{shot_id}.*").relative_to(project_root)),
        }

        def generate_image() -> bytes:
            response = requests.post(
                f"{API_BASE}/{account_id}/ai/run/{MODEL_ID}",
                headers={"Authorization": f"Bearer {api_token}"},
                files={
                    "prompt": (None, prompt),
                    "width": (None, str(WIDTH)),
                    "height": (None, str(HEIGHT)),
                },
                timeout=300,
            )
            response.raise_for_status()
            result = response.json()
            if not result.get("success"):
                raise RuntimeError("Cloudflare reported an unsuccessful keyframe generation.")
            encoded = result.get("result", {}).get("image")
            if not encoded:
                raise ValueError("Cloudflare response did not include image data.")
            image_bytes = base64.b64decode(encoded, validate=True)
            extension_holder["value"] = get_image_extension(image_bytes)
            return image_bytes

        def log_attempt(**record: Any) -> None:
            if extension_holder.get("value"):
                parameters["output"] = str(
                    (output_dir / f"{shot_id}{extension_holder['value']}").relative_to(project_root)
                )
            record_model_attempt(**record, log_path=runs_file)

        try:
            image_bytes = run_with_retries(
                generate_image,
                stage="keyframes",
                shot_id=shot_id,
                provider="cloudflare_workers_ai",
                model=MODEL_ID,
                parameters=parameters,
                max_attempts=3,
                logger=log_attempt,
            )
            output_path = output_dir / f"{shot_id}{extension_holder['value']}"
            output_path.write_bytes(image_bytes)
            parameters["output"] = str(output_path.relative_to(project_root))
            generated.append(output_path)
            print(f"SUCCESS: {shot_id} saved to {output_path}")
        except Exception as error:
            print(f"ERROR: Keyframe generation failed for {shot_id}: {error}")
            return {"status": "failed", "outputs": generated}

    return {"status": "success", "outputs": generated}


def _existing_image(directory: Path, shot_id: str) -> Path | None:
    """Return an existing supported image only when its bytes validate."""
    for extension in (".png", ".jpg", ".webp"):
        candidate = directory / f"{shot_id}{extension}"
        if candidate.is_file():
            try:
                if get_image_extension(candidate.read_bytes()) == extension:
                    return candidate
            except (OSError, ValueError):
                continue
    return None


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
