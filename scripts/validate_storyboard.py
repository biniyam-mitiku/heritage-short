
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator


# Resolve paths relative to the repository root
ROOT_DIR = Path(__file__).resolve().parents[1]
STORYBOARD_PATH = ROOT_DIR / "storyboard.json"
SCHEMA_PATH = ROOT_DIR / "schema" / "storyboard.schema.json"


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_storyboard():
    # 1. Check that required files exist
    for path in [STORYBOARD_PATH, SCHEMA_PATH]:
        if not path.exists():
            print(f"ERROR: Required file not found: {path}")
            return False

    try:
        storyboard = load_json(STORYBOARD_PATH)
        schema = load_json(SCHEMA_PATH)
    except json.JSONDecodeError as error:
        print(f"ERROR: Invalid JSON: {error}")
        return False

    # 2. Validate the schema itself
    try:
        Draft202012Validator.check_schema(schema)
    except Exception as error:
        print(f"ERROR: Invalid JSON Schema: {error}")
        return False

    # 3. Validate storyboard against the schema
    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(storyboard),
        key=lambda error: list(error.absolute_path)
    )

    if errors:
        print("\nSCHEMA VALIDATION FAILED:")
        for error in errors:
            location = ".".join(str(part) for part in error.absolute_path)
            print(f"- {location or 'root'}: {error.message}")
        return False

    print("PASS: Storyboard matches the JSON Schema.")

    # 4. Check shot ID uniqueness
    shots = storyboard["shots"]
    shot_ids = [shot["id"] for shot in shots]

    if len(shot_ids) != len(set(shot_ids)):
        print("FAIL: Duplicate shot IDs found.")
        return False

    print("PASS: All shot IDs are unique.")

    # 5. Check total duration
    total_duration = sum(
        shot["duration_seconds"] for shot in shots
    )
    target_duration = storyboard["target_duration_seconds"]

    if abs(total_duration - target_duration) > 0.01:
        print(
            f"FAIL: Shot durations total {total_duration}s, "
            f"but target is {target_duration}s."
        )
        return False

    if not 60 <= total_duration <= 90:
        print(
            f"FAIL: Total duration {total_duration}s "
            "is outside the required 60–90 second range."
        )
        return False

    print(f"PASS: Total duration is {total_duration}s.")

    # 6. Narration sanity check
    narration = " ".join(
        shot["narration"] for shot in shots
    )
    word_count = len(narration.split())
    speaking_rate = word_count / total_duration

    print(f"\nNarration word count: {word_count}")
    print(f"Approximate speaking rate: {speaking_rate:.2f} words/second")

    if not 130 <= word_count <= 220:
        print("WARNING: Narration is outside the suggested 130–220 word range.")
    else:
        print("PASS: Narration word count is within the suggested range.")

    print("\nSTORYBOARD VALIDATION SUCCESSFUL.")
    return True


if __name__ == "__main__":
    success = validate_storyboard()
    sys.exit(0 if success else 1)
