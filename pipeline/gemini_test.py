
import json
import os
import time

from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ENV_FILE = PROJECT_ROOT / ".env"
RUNS_FILE = PROJECT_ROOT / "runs.jsonl"

MODEL_ID = "gemini-3.8-flash"

TEST_PROMPT = (
    "In two concise sentences, explain why a storyboard "
    "is important when producing a short film."
)


# --------------------------------------------------
# Utilities
# --------------------------------------------------

def log_run(record):
    """Append an experiment record to runs.jsonl."""

    with RUNS_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def create_run_record(status, latency_ms, **extra):
    """Create a consistent experiment record."""

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "provider": "google_gemini",
        "model": MODEL_ID,
        "task": "text_generation_smoke_test",
        "api": "generate_content",
        "status": status,
        "latency_ms": latency_ms,
        "input_chars": len(TEST_PROMPT),
        **extra,
    }


# --------------------------------------------------
# Gemini text-generation test
# --------------------------------------------------

def test_gemini():

    # Load only the project's .env file.
    # override=True ensures it takes precedence over
    # any stale GEMINI_API_KEY in the shell environment.
    load_dotenv(dotenv_path=ENV_FILE, override=True)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            f"GEMINI_API_KEY is missing. Check {ENV_FILE}."
        )

    if api_key != api_key.strip():
        raise RuntimeError(
            "GEMINI_API_KEY contains surrounding whitespace."
        )

    print("Gemini text-generation smoke test")
    print(f"Model: {MODEL_ID}")
    print(f".env file found: {ENV_FILE.exists()}")
    print(f"API key loaded: {bool(api_key)}")
    print(f"API key length: {len(api_key)}")

    # Use the same API version configuration as the
    # successful TTS smoke test.
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta"),
    )

    start_time = time.perf_counter()

    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=TEST_PROMPT,
            config=types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=150,
            ),
        )

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        generated_text = response.text

        if not generated_text or not generated_text.strip():
            raise ValueError(
                "Gemini returned an empty text response."
            )

        record = create_run_record(
            status="success",
            latency_ms=latency_ms,
            output_chars=len(generated_text),
            finish_reason=(
                str(response.candidates[0].finish_reason)
                if response.candidates
                else None
            ),
        )

        log_run(record)

        print("\nGemini API smoke test successful!")
        print(f"Model: {MODEL_ID}")
        print(f"Latency: {latency_ms} ms")
        print(f"Output characters: {len(generated_text)}")

        print("\nGenerated response:")
        print(generated_text)

        return generated_text

    except Exception as error:

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        record = create_run_record(
            status="failure",
            latency_ms=latency_ms,
            error_type=type(error).__name__,
            error=str(error)[:500],
        )

        log_run(record)

        print("\nGemini API smoke test failed.")
        print(f"Error type: {type(error).__name__}")
        print(f"Latency: {latency_ms} ms")
        print(f"Error: {error}")

        raise

    finally:
        client.close()


if __name__ == "__main__":
    test_gemini()
