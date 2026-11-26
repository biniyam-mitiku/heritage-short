"""Load and validate the project's storyboard."""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


PROJECT_ROOT = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT_ROOT / "storyboard.json"
SCHEMA_PATH = PROJECT_ROOT / "schema" / "storyboard.schema.json"


class StoryboardError(ValueError):
    """Raised when the storyboard cannot be loaded or validated."""


def load_storyboard() -> dict[str, Any]:
    """Load storyboard.json, validate it, and return the parsed dictionary."""
    for path in (STORYBOARD_PATH, SCHEMA_PATH):
        if not path.is_file():
            raise StoryboardError(f"Required file not found: {path}")

    try:
        with STORYBOARD_PATH.open(encoding="utf-8") as file:
            storyboard = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise StoryboardError(f"Invalid JSON in {STORYBOARD_PATH}: {error}") from error

    try:
        with SCHEMA_PATH.open(encoding="utf-8") as file:
            schema = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise StoryboardError(f"Invalid JSON in {SCHEMA_PATH}: {error}") from error

    try:
        Draft202012Validator.check_schema(schema)
    except Exception as error:
        raise StoryboardError(f"Invalid JSON Schema in {SCHEMA_PATH}: {error}") from error

    errors = sorted(
        Draft202012Validator(schema).iter_errors(storyboard),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        details = []
        for error in errors:
            location = ".".join(str(part) for part in error.absolute_path) or "root"
            details.append(f"- {location}: {error.message}")
        raise StoryboardError("Storyboard does not match the schema:\n" + "\n".join(details))

    shots = storyboard["shots"]
    shot_ids = [shot["id"] for shot in shots]
    if len(shot_ids) != len(set(shot_ids)):
        raise StoryboardError("Duplicate shot IDs found.")

    total_duration = sum(shot["duration_seconds"] for shot in shots)
    target_duration = storyboard["target_duration_seconds"]
    if abs(total_duration - target_duration) > 0.01:
        raise StoryboardError(
            f"Shot durations total {total_duration}s, but target is {target_duration}s."
        )
    if not 60 <= total_duration <= 90:
        raise StoryboardError(
            f"Total duration {total_duration}s is outside the required 60–90 second range."
        )

    word_count = len(" ".join(shot["narration"] for shot in shots).split())
    if not 130 <= word_count <= 220:
        print(f"WARNING: Narration word count ({word_count}) is outside the suggested 130–220 range.")

    return storyboard
