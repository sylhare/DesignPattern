from abc import ABC, abstractmethod
from typing import Generic, Set, TypeVar

T = TypeVar("T")


class Observer(ABC, Generic[T]):
    @abstractmethod
    def update(self, data: T) -> None:
        pass


class Observable(Generic[T]):
    def __init__(self) -> None:
        self._observers: Set[Observer[T]] = set()

    def subscribe(self, observer: Observer[T]) -> None:
        self._observers.add(observer)

    def unsubscribe(self, observer: Observer[T]) -> None:
        self._observers.discard(observer)

    def notify(self, data: T) -> None:
        for observer in list(self._observers):
            observer.update(data)

    @property
    def observer_count(self) -> int:
        return len(self._observers)
