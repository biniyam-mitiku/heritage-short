"""Command-line wrapper for the reusable storyboard validator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline.storyboard import StoryboardError, load_storyboard


def validate_storyboard() -> bool:
    try:
        load_storyboard()
    except StoryboardError as error:
        print(f"ERROR: {error}")
        return False
    print("STORYBOARD VALIDATION SUCCESSFUL.")
    return True


if __name__ == "__main__":
    sys.exit(0 if validate_storyboard() else 1)
