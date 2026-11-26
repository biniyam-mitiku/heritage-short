"""Small input-hash cache for generated pipeline outputs."""

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / "outputs" / ".cache"


def _file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def deterministic_input_hash(
    stage: str,
    input_data: Any,
    *,
    shot_id: str | None = None,
    model_id: str | None = None,
    parameters: Any = None,
    upstream_files: Iterable[Path] = (),
) -> str:
    """Hash explicit stage inputs and content hashes of upstream files."""
    upstream = []
    for raw_path in upstream_files:
        path = Path(raw_path)
        if not path.is_file():
            raise FileNotFoundError(f"Upstream file not found: {path}")
        upstream.append({"path": path.name, "sha256": _file_hash(path)})
    upstream.sort(key=lambda item: (item["path"], item["sha256"]))

    payload = {
        "stage": stage,
        "shot_id": shot_id,
        "input_data": input_data,
        "model_id": model_id,
        "parameters": parameters,
        "upstream_files": upstream,
    }
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _entry_path(cache_dir: Path, stage: str, shot_id: str | None) -> Path:
    # Hash identifiers for safe, stable filenames; retain identity in metadata.
    identity = json.dumps([stage, shot_id], separators=(",", ":"))
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    return cache_dir / f"{key}.json"


def is_output_reusable(
    output_path: Path,
    input_hash: str,
    *,
    stage: str,
    shot_id: str | None = None,
    cache_dir: Path = CACHE_DIR,
) -> bool:
    """Return true only for a matching cache record and an existing output."""
    output_path = Path(output_path)
    if not output_path.is_file():
        return False
    try:
        record = json.loads(_entry_path(Path(cache_dir), stage, shot_id).read_text(encoding="utf-8"))
        return (
            record.get("status") == "success"
            and record.get("input_hash") == input_hash
            and record.get("shot_id") == shot_id
            and record.get("output") == str(output_path.resolve())
        )
    except (OSError, json.JSONDecodeError):
        return False


def record_successful_output(
    output_path: Path,
    input_hash: str,
    *,
    stage: str,
    shot_id: str | None = None,
    cache_dir: Path = CACHE_DIR,
) -> None:
    """Atomically record a successful, existing output; never cache failures."""
    output_path = Path(output_path)
    if not output_path.is_file():
        raise FileNotFoundError(f"Cannot cache missing output: {output_path}")

    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    entry = _entry_path(cache_dir, stage, shot_id)
    record = {
        "stage": stage,
        "shot_id": shot_id,
        "input_hash": input_hash,
        "output": str(output_path.resolve()),
        "status": "success",
    }

    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=cache_dir, delete=False
        ) as temporary:
            temporary_name = temporary.name
            json.dump(record, temporary, sort_keys=True)
            temporary.write("\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_name, entry)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)
