"""Unit tests for Hexagonal, MVC, and DDD architectural reference slices."""

from decimal import Decimal

import pytest

from design_patterns.architectures.ddd_slice.aggregate import (
    Order,
    OrderStatus,
)
from design_patterns.architectures.ddd_slice.events import (
    OrderCancelledEvent,
    OrderConfirmedEvent,
    OrderCreatedEvent,
    OrderLineAddedEvent,
)
from design_patterns.architectures.ddd_slice.repository import InMemoryOrderRepository
from design_patterns.architectures.ddd_slice.value_objects import (
    Money,
    OrderId,
    ProductId,
)
from design_patterns.architectures.hexagonal.adapters import (
    InMemoryNotificationAdapter,
    InMemoryUserRepository,
)
from design_patterns.architectures.hexagonal.domain import (
    InvalidUserDataError,
    User,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from design_patterns.architectures.hexagonal.service import UserService
from design_patterns.architectures.mvc.controller import TaskController
from design_patterns.architectures.mvc.model import TaskModel
from design_patterns.architectures.mvc.view import TaskView

# ============================================================================
# Hexagonal Architecture Tests
# ============================================================================


class TestHexagonalArchitecture:
    """Test suite for Hexagonal (Ports and Adapters) architecture."""

    def test_successful_user_registration(self) -> None:
        repo = InMemoryUserRepository()
        notifier = InMemoryNotificationAdapter()
        service = UserService(repository=repo, notifier=notifier)

        user = service.register_user("usr-1", "Alice", "alice@example.com")

        assert user.id == "usr-1"
        assert user.name == "Alice"
        assert user.email == "alice@example.com"
        assert user.is_active is True

        persisted = repo.get_by_id("usr-1")
        assert persisted == user
        assert len(notifier.sent_messages) == 1
        recipient, msg = notifier.sent_messages[0]
        assert recipient == "alice@example.com"
        assert "Welcome to the platform, Alice!" in msg

    def test_duplicate_email_registration_rejected(self) -> None:
        repo = InMemoryUserRepository()
        notifier = InMemoryNotificationAdapter()
        service = UserService(repository=repo, notifier=notifier)

        service.register_user("usr-1", "Alice", "alice@example.com")

        with pytest.raises(UserAlreadyExistsError):
            service.register_user("usr-2", "Bob", "alice@example.com")

        assert repo.count() == 1
        assert len(notifier.sent_messages) == 1

    def test_duplicate_id_registration_rejected(self) -> None:
        repo = InMemoryUserRepository()
        notifier = InMemoryNotificationAdapter()
        service = UserService(repository=repo, notifier=notifier)

        service.register_user("usr-1", "Alice", "alice@example.com")

        with pytest.raises(UserAlreadyExistsError):
            service.register_user("usr-1", "Duplicate Alice", "other@example.com")

    def test_deactivate_user(self) -> None:
        repo = InMemoryUserRepository()
        notifier = InMemoryNotificationAdapter()
        service = UserService(repository=repo, notifier=notifier)

        service.register_user("usr-1", "Alice", "alice@example.com")
        deactivated = service.deactivate_user("usr-1")

        assert deactivated.is_active is False
        retrieved = repo.get_by_id("usr-1")
        assert retrieved is not None
        assert retrieved.is_active is False

    def test_deactivate_nonexistent_user_raises_error(self) -> None:
        repo = InMemoryUserRepository()
        notifier = InMemoryNotificationAdapter()
        service = UserService(repository=repo, notifier=notifier)

        with pytest.raises(UserNotFoundError):
            service.deactivate_user("usr-999")

    def test_domain_user_validation(self) -> None:
        with pytest.raises(InvalidUserDataError, match="User id cannot be empty"):
            User(id="", name="Alice", email="alice@example.com")

        with pytest.raises(InvalidUserDataError, match="User name cannot be empty"):
            User(id="1", name="", email="alice@example.com")

        with pytest.raises(InvalidUserDataError, match="Invalid user email"):
            User(id="1", name="Alice", email="invalid-email")


# ============================================================================
# MVC Architecture Tests
# ============================================================================


class TestMVCArchitecture:
    """Test suite for Model-View-Controller architecture."""

    def test_task_model_crud_and_invariants(self) -> None:
        model = TaskModel()

        task1 = model.add_task("Write docs")
        task2 = model.add_task("Review PRs")

        assert task1.id == 1
        assert task1.completed is False
        assert task2.id == 2

        all_tasks = model.get_all_tasks()
        assert len(all_tasks) == 2

        toggled = model.toggle_task(1)
        assert toggled.completed is True

        removed = model.remove_task(2)
        assert removed.id == 2
        assert len(model.get_all_tasks()) == 1

        with pytest.raises(ValueError, match="Task title cannot be empty"):
            model.add_task("   ")

    def test_view_rendering(self) -> None:
        view = TaskView()
        model = TaskModel()
        task = model.add_task("Demo task")

        rendered_list = view.render_task_list([task])
        assert "1. [ ] Demo task" in rendered_list

        rendered_item = view.render_task(task)
        assert "Task #1: Demo task [PENDING]" in rendered_item

        msg = view.render_message("Done")
        assert msg == "SUCCESS: Done"

        err = view.render_error("Oops")
        assert err == "ERROR: Oops"

    def test_controller_orchestration(self) -> None:
        model = TaskModel()
        view = TaskView()
        controller = TaskController(model=model, view=view)

        # Add task
        add_res = controller.add_task("Fix bug")
        assert "SUCCESS: Added task 'Fix bug' with ID 1" in add_res

        # Add invalid task
        err_res = controller.add_task("")
        assert "ERROR: Task title cannot be empty." in err_res

        # List tasks
        list_res = controller.list_tasks()
        assert "1. [ ] Fix bug" in list_res

        # Toggle task
        toggle_res = controller.toggle_task(1)
        assert "SUCCESS: Task 1 marked as completed" in toggle_res

        # Delete task
        del_res = controller.delete_task(1)
        assert "SUCCESS: Deleted task 'Fix bug'" in del_res


# ============================================================================
# DDD Slice Tests
# ============================================================================


class TestDDDArchitecture:
    """Test suite for Domain-Driven Design (DDD) tactical slice."""

    def test_money_value_object_invariants_and_operations(self) -> None:
        m1 = Money(Decimal("10.50"), "USD")
        m2 = Money(Decimal("5.25"), "USD")

        total = m1.add(m2)
        assert total.amount == Decimal("15.75")
        assert total.currency == "USD"

        scaled = m1.multiply(3)
        assert scaled.amount == Decimal("31.50")

        # Currency mismatch validation
        eur = Money(Decimal("10.00"), "EUR")
        with pytest.raises(ValueError, match="Currency mismatch"):
            m1.add(eur)

        # Negative amount validation
        with pytest.raises(ValueError, match="amount cannot be negative"):
            Money(Decimal("-5.00"), "USD")

    def test_order_aggregate_lifecycle_and_events(self) -> None:
        order_id = OrderId("ord-101")
        product_id1 = ProductId("prod-A")
        product_id2 = ProductId("prod-B")

        order = Order.create(order_id=order_id, customer_id="cust-1")
        assert order.status == OrderStatus.DRAFT

        # Verify OrderCreatedEvent
        events = order.pull_events()
        assert len(events) == 1
        assert isinstance(events[0], OrderCreatedEvent)
        assert events[0].order_id == "ord-101"

        # Add lines
        order.add_line(
            line_id="line-1",
            product_id=product_id1,
            unit_price=Money(Decimal("25.00"), "USD"),
            quantity=2,
        )
        order.add_line(
            line_id="line-2",
            product_id=product_id2,
            unit_price=Money(Decimal("10.00"), "USD"),
            quantity=1,
        )

        assert order.total().amount == Decimal("60.00")
        assert order.total().currency == "USD"

        events = order.pull_events()
        assert len(events) == 2
        assert isinstance(events[0], OrderLineAddedEvent)
        assert events[0].quantity == 2

        # Confirm order
        order.confirm()
        assert order.status == OrderStatus.CONFIRMED

        events = order.pull_events()
        assert len(events) == 1
        assert isinstance(events[0], OrderConfirmedEvent)
        assert events[0].total_amount == Decimal("60.00")

        # Invariant: Cannot add lines after confirmation
        with pytest.raises(ValueError, match="Cannot add items to an order with status CONFIRMED"):
            order.add_line("line-3", product_id1, Money(Decimal("10.00"), "USD"), 1)

    def test_order_cannot_confirm_empty(self) -> None:
        order = Order.create(OrderId("ord-empty"), "cust-2")
        order.pull_events()  # Clear created event

        with pytest.raises(ValueError, match="Cannot confirm an empty order"):
            order.confirm()

    def test_order_cancellation(self) -> None:
        order = Order.create(OrderId("ord-cancel"), "cust-3")
        order.cancel(reason="Customer requested cancellation")
        assert order.status == OrderStatus.CANCELLED
        events = order.pull_events()
        assert any(isinstance(e, OrderCancelledEvent) for e in events)
        with pytest.raises(ValueError, match="already cancelled"):
            order.cancel()

    def test_order_repository_persistence(self) -> None:
        repo = InMemoryOrderRepository()
        order_id = OrderId("ord-repo-1")
        order = Order.create(order_id=order_id, customer_id="cust-repo")
        order.add_line("line-1", ProductId("prod-1"), Money(Decimal("15.00"), "USD"), 1)

        repo.save(order)
        assert repo.count() == 1

        retrieved = repo.get_by_id(order_id)
        assert retrieved is not None
        assert retrieved.id == order_id
        assert retrieved.total().amount == Decimal("15.00")

        deleted = repo.delete(order_id)
        assert deleted is True
        assert repo.get_by_id(order_id) is None
