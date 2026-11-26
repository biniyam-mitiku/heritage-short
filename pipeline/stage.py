"""Shared result and path conventions for production stages."""

from pathlib import Path
from typing import Any, TypedDict

OUTPUT_DIRECTORIES = {
    "script": "script",
    "keyframes": "keyframes",
    "shots": "shots",
    "narration": "narration",
    "music": "music",
    "assembly": "final",
}


class StageResult(TypedDict):
    status: str
    outputs: list[Path]


def stage_result() -> StageResult:
    """Return the standard result for a stage that is not implemented yet."""
    return {"status": "not_implemented", "outputs": []}


def output_dir(project_root: Path, stage: str, *, create: bool = False) -> Path:
    """Return a stage output directory, creating it only when requested."""
    try:
        directory_name = OUTPUT_DIRECTORIES[stage]
    except KeyError as error:
        raise ValueError(f"Unknown pipeline stage: {stage}") from error

    directory = Path(project_root).resolve() / "outputs" / directory_name
    if create:
        directory.mkdir(parents=True, exist_ok=True)
    return directory


def shot_output_path(
    project_root: Path,
    stage: str,
    storyboard: dict[str, Any],
    shot_id: str,
    suffix: str,
    *,
    create_dir: bool = False,
) -> Path:
    """Build a filename from an actual storyboard ID, e.g. shot_01.wav."""
    shot_ids = {shot["id"] for shot in storyboard["shots"]}
    if shot_id not in shot_ids:
        raise ValueError(f"Shot ID is not present in the storyboard: {shot_id}")
    if not suffix.startswith(".") or suffix == ".":
        raise ValueError("suffix must be a file extension such as '.wav'")
    return output_dir(project_root, stage, create=create_dir) / f"{shot_id}{suffix}"
