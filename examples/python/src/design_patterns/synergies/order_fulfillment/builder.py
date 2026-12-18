"""Builder pattern for Order aggregate."""

from __future__ import annotations

from .models import Order, OrderItem


class OrderBuilder:
    """Builder to construct an Order aggregate with invariant validation."""

    def __init__(self) -> None:
        self._id: str = ""
        self._customer_email: str = ""
        self._items: list[OrderItem] = []

    def with_id(self, order_id: str) -> OrderBuilder:
        self._id = order_id
        return self

    def with_customer_email(self, email: str) -> OrderBuilder:
        self._customer_email = email
        return self

    def add_item(self, item_id: str, name: str, price: float, quantity: int = 1) -> OrderBuilder:
        if not item_id or not item_id.strip():
            raise ValueError("Item ID cannot be empty")
        if not name or not name.strip():
            raise ValueError("Item name cannot be empty")
        if price < 0:
            raise ValueError("Item price cannot be negative")
        if quantity <= 0:
            raise ValueError("Item quantity must be greater than zero")

        self._items.append(OrderItem(id=item_id, name=name, price=price, quantity=quantity))
        return self

    def build(self) -> Order:
        if not self._id or not self._id.strip():
            raise ValueError("Order ID cannot be empty")
        if not self._customer_email or "@" not in self._customer_email:
            raise ValueError(f"Invalid customer email: {self._customer_email}")
        if not self._items:
            raise ValueError("Order must contain at least one item")

        return Order(self._id, self._customer_email, self._items)
