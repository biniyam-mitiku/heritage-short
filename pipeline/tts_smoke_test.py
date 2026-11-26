
import os
import json
import time
import wave
import base64
from pathlib import Path
from datetime import datetime, timezone

from google import genai
from google.genai import types


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

MODEL = "gemini-3.8-flash-tts"
VOICE = "Kore"

OUTPUT_DIR = Path("outputs/audio")
OUTPUT_FILE = OUTPUT_DIR / "tts_smoke_test.wav"
RUN_LOG = Path("runs.jsonl")

NARRATION = """
Some stories begin in remarkable places.
Others begin in ordinary moments: a familiar road,
a quiet morning, or a voice that stays with us.
Over time, these moments become part of who we are.
And when we tell them, we keep their meaning alive.
"""


# --------------------------------------------------
# 2. Validate API key and initialize client
# --------------------------------------------------
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Set it in your terminal first."
    )

client = genai.Client(
    api_key=api_key,
    http_options={"api_version": "v1beta"}
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 3. Generate narration and measure request latency
# --------------------------------------------------

print(f"Model: {MODEL}")
print(f"Voice: {VOICE}")
print("Generating narration...")

start_time = time.perf_counter()

response = client.models.generate_content(
    model=MODEL,
    contents=NARRATION,
    config=types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name=VOICE
                )
            )
        )
    )
)

latency_seconds = time.perf_counter() - start_time

# Find the returned audio data.
audio_data = None

for candidate in response.candidates or []:
    for part in candidate.content.parts or []:
        if part.inline_data and part.inline_data.data:
            audio_data = part.inline_data.data
            break
    if audio_data:
        break

if audio_data is None:
    raise RuntimeError("Gemini returned no audio data.")

# Decode only if the SDK returned base64 text.
if isinstance(audio_data, str):
    audio_data = base64.b64decode(audio_data)


# --------------------------------------------------
# 4. Save WAV file
# --------------------------------------------------

OUTPUT_FILE.write_bytes(audio_data)

if not OUTPUT_FILE.exists() or OUTPUT_FILE.stat().st_size == 0:
    raise RuntimeError("Audio file was not saved correctly.")


# --------------------------------------------------
# 5. Inspect WAV properties
# --------------------------------------------------

with wave.open(str(OUTPUT_FILE), "rb") as wav:
    channels = wav.getnchannels()
    sample_width = wav.getsampwidth()
    sample_rate = wav.getframerate()
    frames = wav.getnframes()
    duration_seconds = frames / sample_rate

file_size_bytes = OUTPUT_FILE.stat().st_size


# --------------------------------------------------
# 6. Record the run
# --------------------------------------------------

run_record = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "stage": "narration",
    "model": MODEL,
    "voice": VOICE,
    "language": "English",
    "latency_seconds": round(latency_seconds, 3),
    "audio_duration_seconds": round(duration_seconds, 3),
    "sample_rate_hz": sample_rate,
    "channels": channels,
    "sample_width_bytes": sample_width,
    "file_size_bytes": file_size_bytes,
    "output_file": str(OUTPUT_FILE),
    "cost_status": "free-tier usage; verify account quota",
    "status": "success"
}

with RUN_LOG.open("a", encoding="utf-8") as file:
    file.write(json.dumps(run_record) + "\n")


# --------------------------------------------------
# 7. Display results
# --------------------------------------------------

print("\n========== TTS SMOKE TEST RESULTS ==========")
print(f"Status: SUCCESS")
print(f"Model: {MODEL}")
print(f"Voice: {VOICE}")
print(f"Request latency: {latency_seconds:.2f} seconds")
print(f"Audio duration: {duration_seconds:.2f} seconds")
print(f"Sample rate: {sample_rate} Hz")
print(f"Channels: {channels}")
print(f"File size: {file_size_bytes:,} bytes")
print(f"Saved audio: {OUTPUT_FILE}")
print(f"Run log: {RUN_LOG}")
print("============================================")
