"""Domain-Driven Design: Aggregate Root and Entities."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from .events import (
    DomainEvent,
    OrderCancelledEvent,
    OrderConfirmedEvent,
    OrderCreatedEvent,
    OrderLineAddedEvent,
)
from .value_objects import (
    Money,
    OrderId,
    ProductId,
)


class OrderStatus(str, Enum):
    """Lifecycle states for an Order aggregate."""

    DRAFT = "DRAFT"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


@dataclass
class OrderLine:
    """Internal entity owned and governed by the Order aggregate."""

    line_id: str
    product_id: ProductId
    unit_price: Money
    quantity: int

    def __post_init__(self) -> None:
        if not self.line_id or not self.line_id.strip():
            raise ValueError("Line ID cannot be empty.")
        if self.quantity <= 0:
            raise ValueError("Order line quantity must be strictly positive.")

    def total_price(self) -> Money:
        """Calculate line item subtotal."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate Root ensuring transactional boundary and business invariants."""

    def __init__(
        self,
        order_id: OrderId,
        customer_id: str,
        status: OrderStatus = OrderStatus.DRAFT,
    ) -> None:
        if not customer_id or not customer_id.strip():
            raise ValueError("Customer ID cannot be empty.")

        self._id = order_id
        self._customer_id = customer_id.strip()
        self._status = status
        self._lines: list[OrderLine] = []
        self._events: list[DomainEvent] = []

    @classmethod
    def create(cls, order_id: OrderId, customer_id: str) -> Order:
        """Factory method to construct a new Order aggregate and record event."""
        order = cls(order_id=order_id, customer_id=customer_id)
        order._record_event(
            OrderCreatedEvent(order_id=order_id.value, customer_id=customer_id)
        )
        return order

    @property
    def id(self) -> OrderId:
        return self._id

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def lines(self) -> tuple[OrderLine, ...]:
        return tuple(self._lines)

    def add_line(
        self,
        line_id: str,
        product_id: ProductId,
        unit_price: Money,
        quantity: int,
    ) -> None:
        """Add an item line to the order ensuring invariant check."""
        if self._status != OrderStatus.DRAFT:
            raise ValueError(f"Cannot add items to an order with status {self._status.value}.")

        line = OrderLine(
            line_id=line_id,
            product_id=product_id,
            unit_price=unit_price,
            quantity=quantity,
        )
        self._lines.append(line)
        self._record_event(
            OrderLineAddedEvent(
                order_id=self._id.value,
                product_id=product_id.value,
                quantity=quantity,
                unit_price=unit_price.amount,
            )
        )

    def total(self) -> Money:
        """Compute aggregate total monetary sum."""
        if not self._lines:
            return Money(amount=Decimal(0), currency="USD")

        currency = self._lines[0].unit_price.currency
        running = Money(amount=Decimal(0), currency=currency)
        for line in self._lines:
            running = running.add(line.total_price())
        return running

    def confirm(self) -> None:
        """Confirm order if state and lines permit."""
        if self._status != OrderStatus.DRAFT:
            raise ValueError(f"Cannot confirm order in {self._status.value} state.")
        if not self._lines:
            raise ValueError("Cannot confirm an empty order without line items.")

        self._status = OrderStatus.CONFIRMED
        order_total = self.total()
        self._record_event(
            OrderConfirmedEvent(
                order_id=self._id.value,
                total_amount=order_total.amount,
                currency=order_total.currency,
            )
        )

    def cancel(self, reason: str = "") -> None:
        """Cancel order."""
        if self._status == OrderStatus.CANCELLED:
            raise ValueError("Order is already cancelled.")

        self._status = OrderStatus.CANCELLED
        self._record_event(
            OrderCancelledEvent(order_id=self._id.value, reason=reason)
        )

    def _record_event(self, event: DomainEvent) -> None:
        self._events.append(event)

    def pull_events(self) -> list[DomainEvent]:
        """Drain and return all recorded uncommitted domain events."""
        events = list(self._events)
        self._events.clear()
        return events
