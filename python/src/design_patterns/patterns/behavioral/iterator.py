from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class CustomIterator(ABC, Generic[T]):
    @abstractmethod
    def has_next(self) -> bool:
        pass

    @abstractmethod
    def next(self) -> Optional[T]:
        pass

    @abstractmethod
    def current(self) -> Optional[T]:
        pass


class ArrayIterator(CustomIterator[T]):
    def __init__(self, items: List[T]) -> None:
        self._items = list(items)
        self._index = 0

    def has_next(self) -> bool:
        return self._index < len(self._items)

    def next(self) -> Optional[T]:
        if self.has_next():
            item = self._items[self._index]
            self._index += 1
            return item
        return None

    def current(self) -> Optional[T]:
        if 0 <= self._index < len(self._items):
            return self._items[self._index]
        return None


class ItemCollection(Generic[T]):
    def __init__(self) -> None:
        self._items: List[T] = []

    def add(self, item: T) -> "ItemCollection[T]":
        self._items.append(item)
        return self

    def __len__(self) -> int:
        return len(self._items)

    def create_iterator(self) -> CustomIterator[T]:
        return ArrayIterator(self._items)
