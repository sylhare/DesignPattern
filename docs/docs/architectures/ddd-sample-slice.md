---
id: ddd-sample-slice
title: Domain-Driven Design (DDD) Reference Slice
sidebar_label: DDD Sample Slice
description: Tactical Domain-Driven Design concepts including Aggregate Roots, Entities, Value Objects, Domain Events, and Repositories.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Domain-Driven Design (DDD) Tactical Slice

**Domain-Driven Design (DDD)**, introduced by Eric Evans,
aligns software design with complex business logic through a shared **Ubiquitous Language** and a suite of tactical
patterns.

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


## Problem Solved & Intent

In large enterprise systems, domain logic often degenerates into an **Anemic Domain Model**,
where classes expose public getters and setters with no invariant validation.
Business logic becomes scattered across controllers, services, and database triggers.
This causes:
- **Corrupted Invariants**: Entities end up in illegal states (e.g. an order with negative totals, or confirmed orders missing line items).
- **Transactional Anomalies**: Multiple users or threads concurrently modify related child entities without aggregate-level consistency boundaries.
- **Cognitive Overload**: Developers cannot infer business rules from code without tracing through dozens of sprawling service methods.

Tactical DDD resolves these issues by enforcing:
1. **Value Objects**: Immutable attributes encapsulating validation and structural equality.
2. **Aggregate Roots**: Single entry points guarding all mutations and consistency boundaries for internal entities.
3. **Domain Events**: Decoupling side effects from transactional state mutations.
4. **Repositories**: Managing whole aggregate lifecycles as cohesive units.


## When to Use & When NOT to Use

### When to Use
- **Complex Core Domains**: Business models with intricate rules, validation constraints, and non-trivial state machines (e.g. e-commerce orders, banking transactions, insurance policies).
- **Long-Lived Enterprise Systems**: Systems maintained by cross-functional teams where domain terminology must strictly mirror business reality (Ubiquitous Language).
- **Event-Driven Architectures**: Applications where state changes trigger auditable domain events and downstream event-driven workflows.

### When NOT to Use
- **Simple CRUD Applications**: Flat database record-keeping apps where entities are just data holders (imposing DDD creates unnecessary abstraction layers).
- **Reporting & Read-Heavy Services**: Analytic dashboards or CQRS query sides where flat DTO projections or raw SQL queries are far more efficient.


## Tactical Building Blocks

### 1. Value Objects
- **Characteristics**: Immutable, identity defined purely by attributes (structural equality), side-effect-free methods.
- **Example**: `Money`, `OrderId`, `ProductId`.
- **Key Invariant**: You cannot add `USD` to `EUR`; money amounts cannot be negative.

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class Money {
  readonly amount: number;
  readonly currency: string;

  constructor(amount: number, currency: string = "USD") {
    if (amount < 0) {
      throw new Error("Money amount cannot be negative.");
    }
    this.amount = amount;
    this.currency = currency.toUpperCase();
  }

  add(other: Money): Money {
    if (this.currency !== other.currency) {
      throw new Error(`Currency mismatch: ${this.currency} vs ${other.currency}`);
    }
    return new Money(this.amount + other.amount, this.currency);
  }
}
```

</TabItem>
<TabItem value="python" label="Python">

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

</TabItem>
</Tabs>


### 2. Entities
- **Characteristics**: Defined by their continuous identity across time and state mutations.
- **Example**: `OrderLine` has an identifier (`line_id`), references a `ProductId`, and holds quantity and price.
- **Access**: External consumers cannot manipulate `OrderLine` directly; all changes must pass through the Aggregate Root.


### 3. Aggregate Root
- **Characteristics**: The primary entry entity guarding an entire cluster of associated entities and value objects.
- **Transactional Boundary**: All invariants within the boundary must be satisfied before transactions commit. External objects may only hold references to the Aggregate Root.
- **Lifecycle Invariants**:
  - Cannot add items to a `CONFIRMED` or `CANCELLED` order.
  - Cannot confirm an order that has no line items.
  - Order total is strictly derived from the sum of its internal line item totals.

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class Order {
  private readonly lines: OrderLine[] = [];
  private readonly events: DomainEvent[] = [];
  private status: OrderStatus = OrderStatus.DRAFT;

  constructor(
    readonly id: OrderId,
    readonly customerId: string
  ) {}

  addLine(lineId: string, productId: ProductId, unitPrice: Money, quantity: number): void {
    if (this.status !== OrderStatus.DRAFT) {
      throw new Error("Cannot add lines to non-draft order.");
    }
    const line = new OrderLine(lineId, productId, unitPrice, quantity);
    this.lines.push(line);
    this.events.push(new OrderLineAddedEvent(this.id.value, productId.value, quantity, unitPrice.amount));
  }

  confirm(): void {
    if (this.lines.length === 0) {
      throw new Error("Cannot confirm an empty order.");
    }
    this.status = OrderStatus.CONFIRMED;
    this.events.push(new OrderConfirmedEvent(this.id.value, this.total().amount, this.total().currency));
  }
}
```

</TabItem>
<TabItem value="python" label="Python">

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

</TabItem>
</Tabs>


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


### 5. Repositories
- **Characteristics**: Encapsulates persistence logic for an entire aggregate root as if it were an in-memory collection.
- **Rule**: Only Aggregate Roots have repositories. There is no `OrderLineRepository`; an `OrderLine` is loaded and saved exclusively through `OrderRepository`.

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface OrderRepository {
  save(order: Order): Promise<void>;
  getById(orderId: OrderId): Promise<Order | null>;
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: OrderId) -> Optional[Order]:
        raise NotImplementedError
```

</TabItem>
</Tabs>

### Source & Test Files on GitHub

- Value Objects: [`value_objects.py`][1]
- Aggregate Root: [`aggregate.py`][2]
- Domain Events: [`events.py`][3]
- Repository: [`repository.py`][4]
- Tests: [`test_architectures.py`][5]


## Further Reading & References

- Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software* (Addison-Wesley, 2003)
- [Martin Fowler: DDD_Aggregate][6]
- [Martin Fowler: ValueObject][7]
- [Martin Fowler: AnemicDomainModel][8]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/ddd_slice/value_objects.py
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/ddd_slice/aggregate.py
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/ddd_slice/events.py
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/ddd_slice/repository.py
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/tests/test_architectures.py
[6]: https://martinfowler.com/bliki/DDD_Aggregate.html
[7]: https://martinfowler.com/bliki/ValueObject.html
[8]: https://martinfowler.com/bliki/AnemicDomainModel.html
