"""Unit tests for the 7-pattern Order Fulfillment Engine synergy."""

import pytest

from design_patterns.synergies.order_fulfillment import (
    CancelledState,
    CancelOrderCommand,
    DiscountDecorator,
    DraftState,
    EmailNotifierObserver,
    InvalidOrderStateTransitionError,
    InventoryReservationObserver,
    OrderBuilder,
    OrderEvent,
    OrderEventPublisher,
    OrderEventType,
    OrderFulfillmentFacade,
    OrderStatus,
    PaidState,
    PremiumPricingStrategy,
    ShippedState,
    StandardPricingStrategy,
    SubmitOrderCommand,
    TaxDecorator,
)


class TestOrderFulfillmentSynergy:
    """Test suite covering all 7 patterns in concert and undo mechanics."""

    # ------------------------------------------------------------------------
    # Pattern 1: Builder
    # ------------------------------------------------------------------------
    def test_builder_constructs_order_successfully(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-py-101")
            .with_customer_email("customer@example.com")
            .add_item("prod-1", "Laptop Stand", 45.0, 1)
            .add_item("prod-2", "USB-C Cable", 15.0, 2)
            .build()
        )

        assert order.id == "ord-py-101"
        assert order.customer_email == "customer@example.com"
        assert len(order.items) == 2
        assert order.subtotal == 75.0
        assert order.status == OrderStatus.DRAFT
        assert isinstance(order.state, DraftState)

    def test_builder_validations(self) -> None:
        with pytest.raises(ValueError, match="Order ID cannot be empty"):
            OrderBuilder().with_customer_email("test@example.com").add_item("p1", "Item", 10).build()

        with pytest.raises(ValueError, match="Invalid customer email"):
            OrderBuilder().with_id("ord-1").with_customer_email("notanemail").add_item("p1", "Item", 10).build()

        with pytest.raises(ValueError, match="Order must contain at least one item"):
            OrderBuilder().with_id("ord-1").with_customer_email("test@example.com").build()

        builder = OrderBuilder()
        with pytest.raises(ValueError, match="Item price cannot be negative"):
            builder.add_item("p1", "Item", -5.0)

        with pytest.raises(ValueError, match="Item quantity must be greater than zero"):
            builder.add_item("p1", "Item", 10.0, 0)

    # ------------------------------------------------------------------------
    # Pattern 2: Strategy
    # ------------------------------------------------------------------------
    def test_pricing_strategies(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-strat")
            .with_customer_email("strat@example.com")
            .add_item("p1", "Widget", 100.0, 2)
            .build()
        )

        standard = StandardPricingStrategy()
        assert standard.calculate(order) == 200.0

        premium = PremiumPricingStrategy(discount_percentage=0.15)
        assert premium.calculate(order) == 170.0

    # ------------------------------------------------------------------------
    # Pattern 3: Decorator
    # ------------------------------------------------------------------------
    def test_pricing_decorators(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-dec")
            .with_customer_email("dec@example.com")
            .add_item("p1", "Gadget", 100.0, 1)
            .build()
        )

        standard = StandardPricingStrategy()
        with_tax = TaxDecorator(standard, tax_rate=0.20)
        assert with_tax.calculate(order) == 120.0

        # Compose discount and tax: 100 - 10% = 90, then +10% tax = 99
        discounted = DiscountDecorator(standard, discount_percentage=0.10)
        with_tax_and_discount = TaxDecorator(discounted, tax_rate=0.10)
        assert with_tax_and_discount.calculate(order) == 99.0

    # ------------------------------------------------------------------------
    # Pattern 4: State
    # ------------------------------------------------------------------------
    def test_state_lifecycle_and_transitions(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-state")
            .with_customer_email("state@example.com")
            .add_item("p1", "Item", 50.0, 1)
            .build()
        )

        assert order.status == OrderStatus.DRAFT
        assert isinstance(order.state, DraftState)

        order.pay()
        assert order.status == OrderStatus.PAID
        assert isinstance(order.state, PaidState)

        order.ship()
        assert order.status == OrderStatus.SHIPPED
        assert isinstance(order.state, ShippedState)

        draft_order = (
            OrderBuilder()
            .with_id("ord-cancel-draft")
            .with_customer_email("cancel@example.com")
            .add_item("p1", "Item", 50.0, 1)
            .build()
        )
        draft_order.cancel()
        assert draft_order.status == OrderStatus.CANCELLED
        assert isinstance(draft_order.state, CancelledState)

    def test_state_invalid_transitions(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-state-inv")
            .with_customer_email("state@example.com")
            .add_item("p1", "Item", 50.0, 1)
            .build()
        )

        with pytest.raises(InvalidOrderStateTransitionError, match="Cannot ship an order in DRAFT state"):
            order.ship()

        order.pay()
        with pytest.raises(InvalidOrderStateTransitionError, match="Order is already paid"):
            order.pay()

        order.ship()
        with pytest.raises(InvalidOrderStateTransitionError, match="Cannot cancel an order that has already been shipped"):
            order.cancel()

    # ------------------------------------------------------------------------
    # Pattern 5: Command (Execute & Undo)
    # ------------------------------------------------------------------------
    def test_command_execute_and_undo(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-cmd")
            .with_customer_email("cmd@example.com")
            .add_item("sku-1", "Headphones", 150.0, 1)
            .build()
        )

        publisher = OrderEventPublisher()
        inventory = InventoryReservationObserver()
        publisher.subscribe(inventory)

        cmd = SubmitOrderCommand(order, StandardPricingStrategy(), publisher)

        assert order.status == OrderStatus.DRAFT
        assert not inventory.is_order_reserved(order.id)

        # Execute
        assert cmd.execute() is True
        assert order.status == OrderStatus.PAID
        assert order.total_price == 150.0
        assert inventory.is_order_reserved(order.id) is True

        # Undo
        assert cmd.undo() is True
        assert order.status == OrderStatus.DRAFT
        assert inventory.is_order_reserved(order.id) is False

    def test_cancel_command_execute_and_undo(self) -> None:
        order = (
            OrderBuilder()
            .with_id("ord-cancel-cmd")
            .with_customer_email("cmd2@example.com")
            .add_item("sku-2", "Mousepad", 25.0, 2)
            .build()
        )

        publisher = OrderEventPublisher()
        inventory = InventoryReservationObserver()
        publisher.subscribe(inventory)

        submit = SubmitOrderCommand(order, StandardPricingStrategy(), publisher)
        submit.execute()
        assert order.status == OrderStatus.PAID
        assert inventory.is_order_reserved(order.id) is True

        cancel = CancelOrderCommand(order, publisher)
        assert cancel.execute() is True
        assert order.status == OrderStatus.CANCELLED
        assert inventory.is_order_reserved(order.id) is False

        assert cancel.undo() is True
        assert order.status == OrderStatus.PAID
        assert inventory.is_order_reserved(order.id) is True

    # ------------------------------------------------------------------------
    # Pattern 6: Observer
    # ------------------------------------------------------------------------
    def test_observer_notifications(self) -> None:
        publisher = OrderEventPublisher()
        inventory = InventoryReservationObserver()
        email_notifier = EmailNotifierObserver()

        publisher.subscribe(inventory)
        publisher.subscribe(email_notifier)

        order = (
            OrderBuilder()
            .with_id("ord-obs")
            .with_customer_email("alice@example.com")
            .add_item("prod-A", "Tablet", 400.0, 1)
            .build()
        )
        order.total_price = 400.0

        publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_PLACED, order=order))
        assert inventory.is_order_reserved(order.id) is True
        assert inventory.get_reserved_quantity("prod-A") == 1
        assert len(email_notifier.sent_emails) == 1
        assert email_notifier.sent_emails[0].to == "alice@example.com"
        assert "Confirmation" in email_notifier.sent_emails[0].subject

        publisher.notify(OrderEvent(event_type=OrderEventType.ORDER_CANCELLED, order=order))
        assert inventory.is_order_reserved(order.id) is False
        assert inventory.get_reserved_quantity("prod-A") == 0
        assert len(email_notifier.sent_emails) == 2
        assert "Cancellation" in email_notifier.sent_emails[1].subject

    # ------------------------------------------------------------------------
    # Pattern 7: Facade (Two Simple Methods)
    # ------------------------------------------------------------------------
    def test_facade_end_to_end(self) -> None:
        facade = OrderFulfillmentFacade()

        order = (
            OrderBuilder()
            .with_id("ord-facade-py")
            .with_customer_email("buyer@example.com")
            .add_item("item-1", "Monitor", 300.0, 1)
            .add_item("item-2", "Cable", 20.0, 2)
            .build()
        )  # subtotal = 340.0

        # Method 1: place_order
        fulfilled = facade.place_order(
            order,
            is_premium=True,
            discount_rate=0.10,
            tax_rate=0.10,
        )

        assert fulfilled.status == OrderStatus.PAID
        # 340 - 10% premium = 306, - 10% discount = 275.4, + 10% tax = 302.94
        assert fulfilled.total_price == 302.94
        assert facade.inventory_observer.is_order_reserved("ord-facade-py") is True
        assert facade.inventory_observer.get_reserved_quantity("item-1") == 1
        assert len(facade.email_observer.get_emails_for("buyer@example.com")) == 1

        # Method 2: cancel_order
        cancelled = facade.cancel_order("ord-facade-py")
        assert cancelled is True
        assert fulfilled.status == OrderStatus.CANCELLED
        assert facade.inventory_observer.is_order_reserved("ord-facade-py") is False
        assert len(facade.email_observer.get_emails_for("buyer@example.com")) == 2
