from __future__ import annotations

import os
import time
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any, Protocol


class TransactionalResource(Protocol):
    def commit(self) -> None: ...
    def rollback(self) -> None: ...


@contextmanager
def timed_block(
    label: str,
    collector: dict[str, float] | None = None,
) -> Generator[dict[str, Any], None, None]:
    """Context manager measuring execution time of a code block using generator & yield."""
    stats: dict[str, Any] = {"label": label, "elapsed_ms": 0.0}
    start = time.perf_counter()
    try:
        yield stats
    finally:
        elapsed = (time.perf_counter() - start) * 1000.0
        stats["elapsed_ms"] = elapsed
        if collector is not None:
            collector[label] = elapsed


@contextmanager
def managed_transaction(
    resource: TransactionalResource,
) -> Generator[TransactionalResource, None, None]:
    """Context manager that commits changes upon clean exit, or rolls back on exceptions."""
    try:
        yield resource
        resource.commit()
    except Exception:
        resource.rollback()
        raise


@contextmanager
def temporary_env(**kwargs: str | None) -> Generator[None, None, None]:
    """Context manager to temporarily modify os.environ and restore original values upon exit."""
    original_values: dict[str, str | None] = {}
    for key, val in kwargs.items():
        original_values[key] = os.environ.get(key)
        if val is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = str(val)
    try:
        yield
    finally:
        for key, orig in original_values.items():
            if orig is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = orig
