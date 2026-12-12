from abc import ABC, abstractmethod
from typing import Dict


class DataFetcher(ABC):
    @abstractmethod
    def fetch_data(self, query: str) -> str:
        pass


class RealDataFetcher(DataFetcher):
    def __init__(self) -> None:
        self.call_count: int = 0

    def fetch_data(self, query: str) -> str:
        self.call_count += 1
        return f"result_for_{query}"


class CachingDataFetcherProxy(DataFetcher):
    def __init__(self, real_fetcher: RealDataFetcher) -> None:
        self._real_fetcher = real_fetcher
        self._cache: Dict[str, str] = {}

    def fetch_data(self, query: str) -> str:
        if query in self._cache:
            return self._cache[query]
        result = self._real_fetcher.fetch_data(query)
        self._cache[query] = result
        return result

    def get_cache_size(self) -> int:
        return len(self._cache)

    def clear_cache(self) -> None:
        self._cache.clear()
