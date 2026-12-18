"""Domain-Driven Design: Value Objects."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


def _validate_id(name: str, value: str) -> None:
    if not value or not value.strip():
        raise ValueError(f"{name} cannot be empty.")


@dataclass(frozen=True)
class OrderId:
    """Unique immutable identifier for an Order aggregate."""

    value: str

    def __post_init__(self) -> None:
        _validate_id("OrderId", self.value)


@dataclass(frozen=True)
class ProductId:
    """Unique immutable identifier for a Product."""

    value: str

    def __post_init__(self) -> None:
        _validate_id("ProductId", self.value)


@dataclass(frozen=True)
class Money:
    """Immutable monetary representation ensuring precision and currency safety."""

    amount: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < Decimal(0):
            raise ValueError("Money amount cannot be negative.")
        if not self.currency or len(self.currency.strip()) != 3:
            raise ValueError("Currency must be a 3-letter ISO code.")
        object.__setattr__(self, "currency", self.currency.upper())

    def add(self, other: Money) -> Money:
        """Add two monetary values of matching currency."""
        if self.currency != other.currency:
            raise ValueError(
                f"Currency mismatch: cannot add {other.currency} to {self.currency}."
            )
        return Money(amount=self.amount + other.amount, currency=self.currency)

    def multiply(self, factor: int) -> Money:
        """Multiply monetary value by an integer quantity."""
        if factor < 0:
            raise ValueError("Quantity factor cannot be negative.")
        return Money(amount=self.amount * Decimal(factor), currency=self.currency)
