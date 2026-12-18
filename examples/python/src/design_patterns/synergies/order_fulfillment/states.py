"""State pattern implementations for Order lifecycle."""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Order


class OrderStatus(str, Enum):
    DRAFT = "DRAFT"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"


class InvalidOrderStateTransitionError(Exception):
    """Raised when an illegal state transition is attempted on an order."""


class OrderState(ABC):
    """Base abstract state for an Order."""

    @property
    @abstractmethod
    def status(self) -> OrderStatus:
        """Return the current state status."""

    @abstractmethod
    def pay(self, order: Order) -> None:
        """Transition order to paid state."""

    @abstractmethod
    def ship(self, order: Order) -> None:
        """Transition order to shipped state."""

    @abstractmethod
    def cancel(self, order: Order) -> None:
        """Transition order to cancelled state."""


class DraftState(OrderState):
    @property
    def status(self) -> OrderStatus:
        return OrderStatus.DRAFT

    def pay(self, order: Order) -> None:
        order.set_state(PaidState())

    def ship(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Cannot ship an order in DRAFT state")

    def cancel(self, order: Order) -> None:
        order.set_state(CancelledState())


class PaidState(OrderState):
    @property
    def status(self) -> OrderStatus:
        return OrderStatus.PAID

    def pay(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Order is already paid")

    def ship(self, order: Order) -> None:
        order.set_state(ShippedState())

    def cancel(self, order: Order) -> None:
        order.set_state(CancelledState())


class ShippedState(OrderState):
    @property
    def status(self) -> OrderStatus:
        return OrderStatus.SHIPPED

    def pay(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Cannot pay an order that has already been shipped")

    def ship(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Order is already shipped")

    def cancel(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Cannot cancel an order that has already been shipped")


class CancelledState(OrderState):
    @property
    def status(self) -> OrderStatus:
        return OrderStatus.CANCELLED

    def pay(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Cannot pay a cancelled order")

    def ship(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Cannot ship a cancelled order")

    def cancel(self, order: Order) -> None:
        raise InvalidOrderStateTransitionError("Order is already cancelled")
