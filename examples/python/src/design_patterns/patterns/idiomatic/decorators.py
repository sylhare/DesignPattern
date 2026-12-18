from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])


def retry(
    max_attempts: int = 3,
    delay: float = 0.01,
    backoff_factor: float = 1.0,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """Parametrized retry decorator using @functools.wraps to preserve function metadata."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            current_delay = delay
            last_err: BaseException | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as err:
                    last_err = err
                    if attempt == max_attempts:
                        break
                    if current_delay > 0:
                        time.sleep(current_delay)
                    current_delay *= backoff_factor

            if last_err is not None:
                raise last_err
            raise RuntimeError(f"Retry failed for {func.__name__}")

        return cast(F, wrapper)

    return decorator


def timing(collector: list[float] | None = None) -> Callable[[F], F]:
    """Parametrized timing decorator that records elapsed time in milliseconds."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                setattr(wrapper, "last_execution_time_ms", elapsed_ms)  # noqa: B010
                if collector is not None:
                    collector.append(elapsed_ms)

        return cast(F, wrapper)

    return decorator
