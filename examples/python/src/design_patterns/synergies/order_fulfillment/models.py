"""Order Aggregate and OrderItem models."""

from __future__ import annotations

from dataclasses import dataclass

from .states import (
    DraftState,
    OrderState,
    OrderStatus,
)


@dataclass(frozen=True)
class OrderItem:
    id: str
    name: str
    price: float
    quantity: int

    @property
    def subtotal(self) -> float:
        return round(self.price * self.quantity, 2)


class Order:
    """Aggregate root representing an Order."""

    def __init__(self, order_id: str, customer_email: str, items: list[OrderItem]) -> None:
        self.id = order_id
        self.customer_email = customer_email
        self.items = list(items)
        self.total_price: float = 0.0
        self._state: OrderState = DraftState()

    @property
    def subtotal(self) -> float:
        return round(sum(item.price * item.quantity for item in self.items), 2)

    @property
    def state(self) -> OrderState:
        return self._state

    @property
    def status(self) -> OrderStatus:
        return self._state.status

    def set_state(self, state: OrderState) -> None:
        self._state = state

    def pay(self) -> None:
        self._state.pay(self)

    def ship(self) -> None:
        self._state.ship(self)

    def cancel(self) -> None:
        self._state.cancel(self)
