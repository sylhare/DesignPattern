import asyncio
from typing import Any, Callable, Generic, List, Optional, TypeVar

TIn = TypeVar("TIn")
TOut = TypeVar("TOut")


class AsyncPipeline(Generic[TIn, TOut]):
    def __init__(self, stages: Optional[List[Callable[[Any], Any]]] = None) -> None:
        self._stages: List[Callable[[Any], Any]] = list(stages) if stages is not None else []

    @classmethod
    def create(cls) -> "AsyncPipeline[Any, Any]":
        return AsyncPipeline([])

    def pipe(self, stage: Callable[[TOut], Any]) -> "AsyncPipeline[TIn, Any]":
        return AsyncPipeline(self._stages + [stage])

    async def process(self, input_val: TIn) -> TOut:
        current: Any = input_val
        for stage in self._stages:
            if asyncio.iscoroutinefunction(stage):
                current = await stage(current)
            else:
                res = stage(current)
                if asyncio.iscoroutine(res):
                    current = await res
                else:
                    current = res
        return current

    async def process_many(self, inputs: List[TIn]) -> List[TOut]:
        results: List[TOut] = []
        for item in inputs:
            results.append(await self.process(item))
        return results
