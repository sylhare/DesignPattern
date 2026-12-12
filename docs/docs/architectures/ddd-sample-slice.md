---
id: ddd-sample-slice
title: Domain-Driven Design (DDD) Reference Slice
sidebar_label: DDD Sample Slice
description: Tactical Domain-Driven Design concepts including Aggregate Roots, Entities, Value Objects, Domain Events, and Repositories.
---

# Domain-Driven Design (DDD) Tactical Slice

**Domain-Driven Design (DDD)**, introduced by Eric Evans, aligns software design with complex business logic through a shared **Ubiquitous Language** and a suite of tactical patterns.

```mermaid
graph TD
    subgraph AggregateBoundary ["Order Aggregate Boundary"]
        AR[Order : Aggregate Root]
        E[OrderLine : Entity]
        VO1[OrderId : Value Object]
        VO2[ProductId : Value Object]
        VO3[Money : Value Object]

        AR --> VO1
        AR --> E
        E --> VO2
        E --> VO3
    end

    AR -->|emits| DE[Domain Events\nOrderCreated, OrderConfirmed]
    Repo[OrderRepository] -->|loads & saves whole aggregate| AR
```

---

## Tactical Building Blocks

### 1. Value Objects
- **Characteristics**: Immutable, identity defined purely by attributes (structural equality), side-effect-free methods.
- **Example**: `Money`, `OrderId`, `ProductId`.
- **Key Invariant**: You cannot add `USD` to `EUR`; money amounts cannot be negative.

```python
@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < Decimal("0"):
            raise ValueError("Money amount cannot be negative.")
        object.__setattr__(self, "currency", self.currency.upper())

    def add(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError(f"Currency mismatch: {self.currency} vs {other.currency}")
        return Money(amount=self.amount + other.amount, currency=self.currency)
```

---

### 2. Entities
- **Characteristics**: Defined by their identity thread across time and state mutations, not just their attributes.
- **Example**: `OrderLine` has an identifier (`line_id`), references a `ProductId`, and holds quantity and price.
- **Access**: External consumers cannot manipulate `OrderLine` directly; all changes must pass through the Aggregate Root.

---

### 3. Aggregate Root
- **Characteristics**: The primary entry entity guarding an entire cluster of associated entities and value objects.
- **Transactional Boundary**: All invariants within the boundary must be satisfied before transactions commit. External objects may only hold references to the Aggregate Root.
- **Lifecycle Invariants**:
  - Cannot add items to a `CONFIRMED` or `CANCELLED` order.
  - Cannot confirm an order that has no line items.
  - Order total is strictly derived from the sum of its internal line item totals.

```python
class Order:
    def __init__(self, order_id: OrderId, customer_id: str) -> None:
        self._id = order_id
        self._customer_id = customer_id
        self._status = OrderStatus.DRAFT
        self._lines: list[OrderLine] = []
        self._events: list[DomainEvent] = []

    def add_line(self, line_id: str, product_id: ProductId, unit_price: Money, quantity: int) -> None:
        if self._status != OrderStatus.DRAFT:
            raise ValueError("Cannot add lines to non-draft order.")
        line = OrderLine(line_id=line_id, product_id=product_id, unit_price=unit_price, quantity=quantity)
        self._lines.append(line)
        self._record_event(OrderLineAddedEvent(self._id.value, product_id.value, quantity, unit_price.amount))

    def confirm(self) -> None:
        if not self._lines:
            raise ValueError("Cannot confirm an empty order.")
        self._status = OrderStatus.CONFIRMED
        self._record_event(OrderConfirmedEvent(self._id.value, self.total().amount, self.total().currency))
```

---

### 4. Domain Events
- **Characteristics**: Immutable records describing an important domain occurrence that took place in the past.
- **Usage**: Propagated asynchronously or synchronously to side effects (e.g., sending confirmation emails, alerting inventory services) without coupling the aggregate to foreign infrastructure.
- **Example Events**:
  - `OrderCreatedEvent`
  - `OrderLineAddedEvent`
  - `OrderConfirmedEvent`
  - `OrderCancelledEvent`

```mermaid
sequenceDiagram
    participant Client
    participant Order as Order (Aggregate Root)
    participant Repo as OrderRepository
    participant Bus as Event Dispatcher

    Client->>Order: confirm()
    Note over Order: Validates invariants & updates status
    Note over Order: Records OrderConfirmedEvent
    Client->>Repo: save(order)
    Client->>Order: pull_events()
    Order-->>Client: [OrderConfirmedEvent]
    Client->>Bus: publish(OrderConfirmedEvent)
```

---

### 5. Repositories
- **Characteristics**: Encapsulates persistence logic for an entire aggregate root as if it were an in-memory collection.
- **Rule**: Only Aggregate Roots have repositories. There is no `OrderLineRepository`; an `OrderLine` is loaded and saved exclusively through `OrderRepository`.

```python
class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: OrderId) -> Optional[Order]:
        raise NotImplementedError
```
