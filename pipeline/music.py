from pathlib import Path
from typing import Any

from .stage import StageResult, stage_result


def run_music(storyboard: dict[str, Any], project_root: Path) -> StageResult:
    """Music stage interface; production workflow is not implemented yet."""
    return stage_result()
