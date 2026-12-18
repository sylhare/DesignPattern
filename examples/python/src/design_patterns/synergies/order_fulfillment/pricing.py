"""Strategy pattern for Order pricing calculations."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .models import Order


class PricingStrategy(ABC):
    """Abstract Strategy interface for calculating order price."""

    @abstractmethod
    def calculate(self, order: Order) -> float:
        """Calculate the total price for an order."""


class StandardPricingStrategy(PricingStrategy):
    """Standard pricing without base discounts."""

    def calculate(self, order: Order) -> float:
        return round(order.subtotal, 2)


class PremiumPricingStrategy(PricingStrategy):
    """Premium tier pricing with a fixed percentage discount."""

    def __init__(self, discount_percentage: float = 0.10) -> None:
        if not (0.0 <= discount_percentage <= 1.0):
            raise ValueError("Discount percentage must be between 0 and 1")
        self.discount_percentage = discount_percentage

    def calculate(self, order: Order) -> float:
        discounted = order.subtotal * (1.0 - self.discount_percentage)
        return round(discounted, 2)
