import asyncio
from collections.abc import Callable, Coroutine
from typing import Any, TypeVar

T = TypeVar("T")
R = TypeVar("R")


class WorkerPool:
    def __init__(self, concurrency: int) -> None:
        if concurrency <= 0:
            raise ValueError("Concurrency must be greater than 0")
        self._concurrency = concurrency
        self._semaphore = asyncio.Semaphore(concurrency)
        self._active_workers = 0

    @property
    def active_workers(self) -> int:
        return self._active_workers

    async def run(self, coro_func: Callable[[], Coroutine[Any, Any, T]]) -> T:
        async with self._semaphore:
            self._active_workers += 1
            try:
                return await coro_func()
            finally:
                self._active_workers -= 1

    async def run_all(
        self, items: list[T], fn: Callable[[T], Coroutine[Any, Any, R]]
    ) -> list[R]:
        tasks = [self.run(lambda item=x: fn(item)) for x in items]
        return await asyncio.gather(*tasks)
