"""Command pattern implementations with execute and undo capabilities."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .events import OrderEvent, OrderEventPublisher, OrderEventType
from .models import Order
from .pricing import PricingStrategy
from .states import DraftState, OrderState, OrderStatus


class OrderCommand(ABC):
    """Command interface for order lifecycle operations."""

    @abstractmethod
    def execute(self) -> bool:
        """Execute the command."""

    @abstractmethod
    def undo(self) -> bool:
        """Undo the previous execution."""


class SubmitOrderCommand(OrderCommand):
    """Command to calculate pricing, pay the order, and notify observers."""

    def __init__(
        self,
        order: Order,
        pricing_strategy: PricingStrategy,
        publisher: OrderEventPublisher,
    ) -> None:
        self.order = order
        self.pricing_strategy = pricing_strategy
        self.publisher = publisher
        self._previous_state: OrderState | None = None
        self._executed = False

    def execute(self) -> bool:
        self._previous_state = self.order.state
        self.order.total_price = self.pricing_strategy.calculate(self.order)
        self.order.pay()
        self.publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_PLACED, order=self.order))
        self._executed = True
        return True

    def undo(self) -> bool:
        if not self._executed:
            return False
        self.order.set_state(self._previous_state or DraftState())
        self.publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_CANCELLED, order=self.order))
        self._executed = False
        return True


class CancelOrderCommand(OrderCommand):
    """Command to cancel an order and notify observers."""

    def __init__(self, order: Order, publisher: OrderEventPublisher) -> None:
        self.order = order
        self.publisher = publisher
        self._previous_state: OrderState | None = None
        self._executed = False

    def execute(self) -> bool:
        self._previous_state = self.order.state
        self.order.cancel()
        self.publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_CANCELLED, order=self.order))
        self._executed = True
        return True

    def undo(self) -> bool:
        if not self._executed or self._previous_state is None:
            return False
        self.order.set_state(self._previous_state)
        if self._previous_state.status == OrderStatus.PAID:
            self.publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_PLACED, order=self.order))
        self._executed = False
        return True
