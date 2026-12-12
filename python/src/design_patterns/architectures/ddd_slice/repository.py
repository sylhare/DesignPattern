"""Domain-Driven Design: Repository contracts and memory adapter."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .aggregate import Order
from .value_objects import OrderId


class OrderRepository(ABC):
    """Repository port responsible for Order aggregate persistence."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist or update the aggregate."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: OrderId) -> Order | None:
        """Load the Order aggregate by its identifier."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, order_id: OrderId) -> bool:
        """Remove order aggregate from storage."""
        raise NotImplementedError


class InMemoryOrderRepository(OrderRepository):
    """In-memory reference implementation of OrderRepository."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.id.value] = order

    def get_by_id(self, order_id: OrderId) -> Order | None:
        return self._orders.get(order_id.value)

    def delete(self, order_id: OrderId) -> bool:
        return self._orders.pop(order_id.value, None) is not None

    def count(self) -> int:
        return len(self._orders)
