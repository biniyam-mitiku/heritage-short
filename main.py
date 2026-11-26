"""Root entry point for the Heritage Short production pipeline."""

from pathlib import Path
import sys

from pipeline.storyboard import StoryboardError, load_storyboard


PROJECT_ROOT = Path(__file__).resolve().parent

# Intended production order once the stages are implemented:
# storyboard validation/loading -> script -> keyframes -> shots -> narration
# -> music -> assembly


def main() -> int:
    """Validate the storyboard and report pipeline readiness."""
    try:
        load_storyboard()
    except StoryboardError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("PASS: Storyboard validation successful.")
    print("Production stages are not yet connected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
