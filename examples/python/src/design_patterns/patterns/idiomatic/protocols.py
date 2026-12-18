from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Renderable(Protocol):
    """Protocol for entities that can be rendered into a formatted string."""

    def render(self) -> str: ...


@runtime_checkable
class Serializable(Protocol):
    """Protocol for domain objects that can be serialized to a dictionary."""

    def to_dict(self) -> dict[str, Any]: ...


@runtime_checkable
class Repository(Protocol):
    """Protocol for data persistence operations without inheritance coupling."""

    def save(self, entity_id: str, data: dict[str, Any]) -> None: ...
    def find_by_id(self, entity_id: str) -> dict[str, Any] | None: ...


# Concrete domain classes that satisfy protocols via structural subtyping (duck typing)
# Note: they DO NOT inherit from Renderable or Serializable explicitly!

class Article:
    def __init__(self, title: str, content: str, author: str) -> None:
        self.title = title
        self.content = content
        self.author = author

    def render(self) -> str:
        return f"# {self.title}\nBy {self.author}\n\n{self.content}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "content": self.content,
            "author": self.author,
        }


class ProductSummary:
    def __init__(self, sku: str, name: str, price: float) -> None:
        self.sku = sku
        self.name = name
        self.price = price

    def render(self) -> str:
        return f"[{self.sku}] {self.name} - ${self.price:.2f}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "sku": self.sku,
            "name": self.name,
            "price": self.price,
        }


class MemoryRepository:
    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = {}

    def save(self, entity_id: str, data: dict[str, Any]) -> None:
        self._store[entity_id] = dict(data)

    def find_by_id(self, entity_id: str) -> dict[str, Any] | None:
        return self._store.get(entity_id)


def export_rendered(item: Renderable) -> str:
    """Consumes any object adhering to Renderable protocol."""
    return item.render()


def export_payload(item: Serializable) -> dict[str, Any]:
    """Consumes any object adhering to Serializable protocol."""
    return item.to_dict()
