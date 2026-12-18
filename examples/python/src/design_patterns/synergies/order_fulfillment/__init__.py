"""Order Fulfillment Engine: 7-pattern compound synergy module."""

from .builder import OrderBuilder
from .commands import CancelOrderCommand, OrderCommand, SubmitOrderCommand
from .decorators import DiscountDecorator, PricingDecorator, TaxDecorator
from .events import (
    EmailNotifierObserver,
    InventoryReservationObserver,
    OrderEvent,
    OrderEventPublisher,
    OrderEventType,
    OrderObserver,
    SentEmail,
)
from .facade import OrderFulfillmentFacade
from .models import Order, OrderItem
from .pricing import PremiumPricingStrategy, PricingStrategy, StandardPricingStrategy
from .states import (
    CancelledState,
    DraftState,
    InvalidOrderStateTransitionError,
    OrderState,
    OrderStatus,
    PaidState,
    ShippedState,
)

__all__ = [
    "CancelOrderCommand",
    "CancelledState",
    "DiscountDecorator",
    "DraftState",
    "EmailNotifierObserver",
    "InvalidOrderStateTransitionError",
    "InventoryReservationObserver",
    "Order",
    "OrderBuilder",
    "OrderCommand",
    "OrderEvent",
    "OrderEventPublisher",
    "OrderEventType",
    "OrderFulfillmentFacade",
    "OrderItem",
    "OrderObserver",
    "OrderState",
    "OrderStatus",
    "PaidState",
    "PremiumPricingStrategy",
    "PricingDecorator",
    "PricingStrategy",
    "SentEmail",
    "ShippedState",
    "StandardPricingStrategy",
    "SubmitOrderCommand",
    "TaxDecorator",
]
