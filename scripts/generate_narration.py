
import json
import os
import time
import wave
from pathlib import Path
from dotenv import load_dotenv

from google import genai
from google.genai import types


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

STORYBOARD_PATH = ROOT_DIR / "storyboard.json"
OUTPUT_DIR = ROOT_DIR / "outputs" / "narration"
LOG_PATH = ROOT_DIR / "runs.jsonl"

MODEL = "gemini-3.8-flash-tts"
VOICE = "Kore"
SAMPLE_RATE = 24000

ENV_FILE = ROOT_DIR / ".env"


# --------------------------------------------------
# 2. Load storyboard
# --------------------------------------------------

def load_storyboard():
    with STORYBOARD_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# 3. Save generated audio
# --------------------------------------------------

def save_audio(audio_bytes, output_path):
    # Gemini may return PCM audio rather than a WAV container.
    if audio_bytes[:4] == b"RIFF":
        output_path.write_bytes(audio_bytes)
        return

    # Wrap raw 16-bit PCM audio in a WAV container.
    with wave.open(str(output_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(audio_bytes)


# --------------------------------------------------
# 4. Log API generation
# --------------------------------------------------

def log_run(record):
    with LOG_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


# --------------------------------------------------
# 5. Generate one narration clip
# --------------------------------------------------

def generate_clip(shot, client):
    shot_id = shot["id"]
    narration = shot["narration"]

    output_path = OUTPUT_DIR / f"{shot_id}.wav"

    # Skip already generated, non-empty audio files.
    if output_path.is_file() and output_path.stat().st_size > 44:
        print(f"SKIP: {shot_id} already exists.")
        return

    # Delivery instructions, separate from story narration.
    style = (
        "Calm, warm, reflective, and reverent. "
        "Speak clearly at a measured pace. "
        "Use natural pauses and avoid exaggerated emotion."
    )

    print(f"Generating {shot_id}...")

    start_time = time.perf_counter()

    response = client.models.generate_content(
        model=MODEL,
        contents=[{
            "role": "user",
            "parts": [{
                "text": narration,
                "speech_metadata": {
                    "style": style
                }
            }]
        }],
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

    latency = time.perf_counter() - start_time

    audio_part = response.candidates[0].content.parts[0]
    audio_bytes = audio_part.inline_data.data

    save_audio(audio_bytes, output_path)

    record = {
        "stage": "narration",
        "shot_id": shot_id,
        "model": MODEL,
        "voice": VOICE,
        "latency_seconds": round(latency, 3),
        "output": str(output_path.relative_to(ROOT_DIR)),
        "status": "success"
    }

    log_run(record)

    print(
        f"SUCCESS: {shot_id} | "
        f"Latency: {latency:.2f}s | "
        f"Saved: {output_path.name}"
    )

    # Respect Gemini Free Tier request limits.
    time.sleep(22)


# --------------------------------------------------
# 6. Main execution
# --------------------------------------------------

def main():
    load_dotenv(dotenv_path=ENV_FILE)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(f"GEMINI_API_KEY is missing. Check {ENV_FILE}.")
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta")
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    storyboard = load_storyboard()

    for shot in storyboard["shots"]:
        generate_clip(shot, client)

    print("\nNarration generation completed.")
    client.close()


if __name__ == "__main__":
    main()
