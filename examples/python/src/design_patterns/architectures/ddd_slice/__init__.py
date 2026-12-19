"""Domain-Driven Design (DDD) reference slice."""

from .aggregate import (
    Order,
    OrderLine,
    OrderStatus,
)
from .events import (
    DomainEvent,
    OrderCancelledEvent,
    OrderConfirmedEvent,
    OrderCreatedEvent,
    OrderLineAddedEvent,
)
from .repository import (
    InMemoryOrderRepository,
    OrderRepository,
)
from .value_objects import (
    Money,
    OrderId,
    ProductId,
)

__all__ = [
    "DomainEvent",
    "InMemoryOrderRepository",
    "Money",
    "Order",
    "OrderCancelledEvent",
    "OrderConfirmedEvent",
    "OrderCreatedEvent",
    "OrderId",
    "OrderLine",
    "OrderLineAddedEvent",
    "OrderRepository",
    "OrderStatus",
    "ProductId",
]
