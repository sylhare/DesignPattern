"""Decorator pattern for dynamic pricing adjustments (Tax, Discounts)."""

from __future__ import annotations

from abc import ABC

from .models import Order
from .pricing import PricingStrategy


class PricingDecorator(PricingStrategy, ABC):
    """Base decorator wrapping a PricingStrategy."""

    def __init__(self, wrapped: PricingStrategy) -> None:
        self.wrapped = wrapped


class TaxDecorator(PricingDecorator):
    """Applies a tax rate to the wrapped pricing strategy."""

    def __init__(self, wrapped: PricingStrategy, tax_rate: float) -> None:
        super().__init__(wrapped)
        if tax_rate < 0:
            raise ValueError("Tax rate cannot be negative")
        self.tax_rate = tax_rate

    def calculate(self, order: Order) -> float:
        base_price = self.wrapped.calculate(order)
        return round(base_price * (1.0 + self.tax_rate), 2)


class DiscountDecorator(PricingDecorator):
    """Applies a promotional discount percentage to the wrapped strategy."""

    def __init__(self, wrapped: PricingStrategy, discount_percentage: float) -> None:
        super().__init__(wrapped)
        if not (0.0 <= discount_percentage <= 1.0):
            raise ValueError("Discount percentage must be between 0 and 1")
        self.discount_percentage = discount_percentage

    def calculate(self, order: Order) -> float:
        base_price = self.wrapped.calculate(order)
        return round(base_price * (1.0 - self.discount_percentage), 2)
