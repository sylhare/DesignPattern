"""Domain-Driven Design: Domain Events."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal


@dataclass(frozen=True)
class DomainEvent:
    """Base domain event carrying timestamp and telemetry."""

    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class OrderCreatedEvent(DomainEvent):
    """Fired when an Order aggregate is initially instantiated."""

    order_id: str = ""
    customer_id: str = ""


@dataclass(frozen=True)
class OrderLineAddedEvent(DomainEvent):
    """Fired when an item line is appended to an Order."""

    order_id: str = ""
    product_id: str = ""
    quantity: int = 0
    unit_price: Decimal = Decimal(0)


@dataclass(frozen=True)
class OrderConfirmedEvent(DomainEvent):
    """Fired when an order transitions to CONFIRMED state."""

    order_id: str = ""
    total_amount: Decimal = Decimal(0)
    currency: str = "USD"


@dataclass(frozen=True)
class OrderCancelledEvent(DomainEvent):
    """Fired when an order is cancelled."""

    order_id: str = ""
    reason: str = ""
