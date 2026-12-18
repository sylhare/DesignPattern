"""Facade pattern orchestrating the 7 patterns in concert."""

from __future__ import annotations

from .commands import (
    CancelOrderCommand,
    OrderCommand,
    SubmitOrderCommand,
)
from .decorators import (
    DiscountDecorator,
    TaxDecorator,
)
from .events import (
    EmailNotifierObserver,
    InventoryReservationObserver,
    OrderEventPublisher,
)
from .models import Order
from .pricing import (
    PremiumPricingStrategy,
    PricingStrategy,
    StandardPricingStrategy,
)


class OrderFulfillmentFacade:
    """Facade orchestrating the entire lifecycle with 2 simple methods."""

    def __init__(self) -> None:
        self._publisher = OrderEventPublisher()
        self._inventory_observer = InventoryReservationObserver()
        self._email_observer = EmailNotifierObserver()
        self._orders: dict[str, Order] = {}
        self._commands: dict[str, OrderCommand] = {}

        self._publisher.subscribe(self._inventory_observer)
        self._publisher.subscribe(self._email_observer)

    def place_order(
        self,
        order: Order,
        is_premium: bool = False,
        discount_rate: float = 0.0,
        tax_rate: float = 0.0,
    ) -> Order:
        """Method 1 of 2: Places and fulfills an order through the synergy engine."""
        pricing: PricingStrategy = (
            PremiumPricingStrategy() if is_premium else StandardPricingStrategy()
        )

        if discount_rate > 0.0:
            pricing = DiscountDecorator(pricing, discount_rate)
        if tax_rate > 0.0:
            pricing = TaxDecorator(pricing, tax_rate)

        command = SubmitOrderCommand(order, pricing, self._publisher)
        command.execute()

        self._orders[order.id] = order
        self._commands[order.id] = command
        return order

    def cancel_order(self, order_or_id: str | Order) -> bool:
        """Method 2 of 2: Cancels an order, rolling back or marking cancelled."""
        order = self._orders.get(order_or_id) if isinstance(order_or_id, str) else order_or_id
        if order is None:
            raise ValueError(f"Order not found: {order_or_id}")

        command = CancelOrderCommand(order, self._publisher)
        success = command.execute()
        self._commands[order.id] = command
        return success

    def get_order(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def get_last_command(self, order_id: str) -> OrderCommand | None:
        return self._commands.get(order_id)

    @property
    def publisher(self) -> OrderEventPublisher:
        return self._publisher

    @property
    def inventory_observer(self) -> InventoryReservationObserver:
        return self._inventory_observer

    @property
    def email_observer(self) -> EmailNotifierObserver:
        return self._email_observer
