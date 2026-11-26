"""Append structured records for individual model-call attempts."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RUNS_FILE = PROJECT_ROOT / "runs.jsonl"
_SECRET_KEY = re.compile(r"(api[_-]?key|token|secret|credential|password)", re.I)
_BEARER = re.compile(r"(?i)(bearer\s+)[^\s,;]+")


def _safe_value(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            str(key): ("[REDACTED]" if _SECRET_KEY.search(str(key)) else _safe_value(item))
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_safe_value(item) for item in value]
    if isinstance(value, str):
        return _BEARER.sub(r"\1[REDACTED]", value)
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return str(value)


def record_model_attempt(
    *,
    stage: str,
    provider: str,
    model: str,
    parameters: dict[str, Any] | None,
    attempt: int,
    latency_ms: float,
    status: str,
    shot_id: str | None = None,
    seed: int | None = None,
    cost: float | None = None,
    error: BaseException | None = None,
    log_path: Path = RUNS_FILE,
) -> dict[str, Any]:
    """Append one success/failure attempt record and return it."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "shot_id": shot_id,
        "provider": provider,
        "model": model,
        "parameters": _safe_value(parameters or {}),
        "seed": seed,
        "attempt": attempt,
        "latency_ms": round(latency_ms, 3),
        "status": status,
        "cost": cost,
        "error": (
            {"type": type(error).__name__, "message": _BEARER.sub(r"\1[REDACTED]", str(error))}
            if error is not None else None
        ),
    }
    path = Path(log_path)
    try:
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            file.flush()
    except (OSError, TypeError, ValueError) as log_error:
        raise RuntimeError(f"Could not append model-call record to {path}: {log_error}") from log_error
    return record
