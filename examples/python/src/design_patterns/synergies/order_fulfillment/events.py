"""Observer pattern for domain events and listeners."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .models import Order


class OrderEventType(str, Enum):
    ORDER_PLACED = "ORDER_PLACED"
    ORDER_CANCELLED = "ORDER_CANCELLED"


@dataclass
class OrderEvent:
    event_type: OrderEventType
    order: Order
    timestamp: datetime = field(default_factory=datetime.now)


class OrderObserver(ABC):
    """Observer interface for handling order domain events."""

    @abstractmethod
    def on_event(self, event: OrderEvent) -> None:
        """Handle incoming order event."""


class OrderEventPublisher:
    """Subject / Publisher managing subscribers and event dispatch."""

    def __init__(self) -> None:
        self._observers: list[OrderObserver] = []

    def subscribe(self, observer: OrderObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: OrderObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: OrderEvent) -> None:
        for observer in list(self._observers):
            observer.on_event(event)


class InventoryReservationObserver(OrderObserver):
    """Observer that reserves inventory when order is placed and releases on cancellation."""

    def __init__(self) -> None:
        self._reservations: dict[str, int] = {}
        self._reserved_orders: set[str] = set()

    def on_event(self, event: OrderEvent) -> None:
        if event.event_type == OrderEventType.ORDER_PLACED and event.order.id not in self._reserved_orders:
            for item in event.order.items:
                self._reservations[item.id] = self._reservations.get(item.id, 0) + item.quantity
            self._reserved_orders.add(event.order.id)
        elif event.event_type == OrderEventType.ORDER_CANCELLED and event.order.id in self._reserved_orders:
            for item in event.order.items:
                current = self._reservations.get(item.id, 0)
                self._reservations[item.id] = max(0, current - item.quantity)
            self._reserved_orders.remove(event.order.id)

    def is_order_reserved(self, order_id: str) -> bool:
        return order_id in self._reserved_orders

    def get_reserved_quantity(self, item_id: str) -> int:
        return self._reservations.get(item_id, 0)


@dataclass
class SentEmail:
    to: str
    subject: str
    body: str


class EmailNotifierObserver(OrderObserver):
    """Observer that sends notification emails on order status changes."""

    def __init__(self) -> None:
        self.sent_emails: list[SentEmail] = []

    def on_event(self, event: OrderEvent) -> None:
        if event.event_type == OrderEventType.ORDER_PLACED:
            self.sent_emails.append(
                SentEmail(
                    to=event.order.customer_email,
                    subject=f"Order {event.order.id} Confirmation",
                    body=f"Your order for ${event.order.total_price:.2f} has been confirmed.",
                )
            )
        elif event.event_type == OrderEventType.ORDER_CANCELLED:
            self.sent_emails.append(
                SentEmail(
                    to=event.order.customer_email,
                    subject=f"Order {event.order.id} Cancellation",
                    body=f"Your order {event.order.id} has been cancelled.",
                )
            )

    def get_emails_for(self, email: str) -> list[SentEmail]:
        return [e for e in self.sent_emails if e.to == email]
