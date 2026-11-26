from pathlib import Path
from typing import Any

from .stage import StageResult, stage_result


def run_assembly(storyboard: dict[str, Any], project_root: Path) -> StageResult:
    """Assembly stage interface; production workflow is not implemented yet."""
    return stage_result()
