"""Retry helpers for transient model-provider failures."""

import time
from typing import Any, Callable

from .logging_utils import record_model_attempt


class RetryExhaustedError(RuntimeError):
    """Raised when a retryable operation fails on its final attempt."""


def is_retryable_error(error: BaseException) -> bool:
    """Default classifier for common HTTP, connection, and timeout errors."""
    status = getattr(error, "status_code", None)
    response = getattr(error, "response", None)
    status = status or getattr(response, "status_code", None)
    if status is not None:
        try:
            status = int(status)
        except (TypeError, ValueError):
            status = None
        if status is not None:
            return status == 429 or 500 <= status <= 599

    if isinstance(error, (TimeoutError, ConnectionError)):
        return True
    name = type(error).__name__.lower()
    return any(term in name for term in ("timeout", "connection", "temporar", "servererror"))


def run_with_retries(
    operation: Callable[[], Any],
    *,
    stage: str,
    provider: str,
    model: str,
    parameters: dict[str, Any] | None = None,
    shot_id: str | None = None,
    seed: int | None = None,
    max_attempts: int = 3,
    base_delay: float = 1.0,
    retryable: Callable[[BaseException], bool] = is_retryable_error,
    sleep: Callable[[float], None] = time.sleep,
    logger: Callable[..., Any] = record_model_attempt,
) -> Any:
    """Run an operation, logging each attempt and backing off on transient errors."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if base_delay < 0:
        raise ValueError("base_delay cannot be negative")

    for attempt in range(1, max_attempts + 1):
        started = time.perf_counter()
        try:
            result = operation()
        except Exception as error:
            latency_ms = (time.perf_counter() - started) * 1000
            logger(
                stage=stage, shot_id=shot_id, provider=provider, model=model,
                parameters=parameters, seed=seed, attempt=attempt,
                latency_ms=latency_ms, status="failure", cost=None, error=error,
            )
            if not retryable(error):
                raise
            if attempt == max_attempts:
                raise RetryExhaustedError(
                    f"{stage} operation failed after {attempt} attempts"
                ) from error
            sleep(base_delay * (2 ** (attempt - 1)))
        else:
            latency_ms = (time.perf_counter() - started) * 1000
            logger(
                stage=stage, shot_id=shot_id, provider=provider, model=model,
                parameters=parameters, seed=seed, attempt=attempt,
                latency_ms=latency_ms, status="success", cost=None, error=None,
            )
            return result

    raise AssertionError("retry loop ended unexpectedly")
