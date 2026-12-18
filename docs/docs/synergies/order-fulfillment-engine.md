---
id: order-fulfillment-engine
title: Consolidated Pattern Synergy - Order Fulfillment Engine
sidebar_label: Order Fulfillment Engine
description: 7-pattern compound synergy (Builder, Strategy, Decorator, State, Command, Observer, Facade) implemented across 6 languages.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Order Fulfillment Engine: 7-Pattern Consolidated Synergy

In real-world enterprise applications, design patterns rarely operate in isolation.
Textbook implementations often demonstrate patterns against toy examples: a Strategy pattern that calculates a discount,
a State pattern that switches flags, or an Observer pattern that prints to `stdout`.

When building stateful business systems such as an **E-Commerce Order Fulfillment Engine**,
individual patterns break down under operational complexity unless systematically consolidated into a **compound
architectural synergy**.


## Why Individual Patterns Fail to Scale

| Isolated Pattern | Textbook Limitation in Production                                                                                                                        | Consolidated Synergy Solution                                                                                          |
| :--------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------- |
| **Builder**      | Validates construction invariants but knows nothing about pricing policies, state progression, or side effects.                                          | Constructs valid `Order` aggregates and passes them directly to the `Facade` for lifecycle orchestration.              |
| **Strategy**     | Selects an isolated algorithm (e.g. Standard vs. Premium pricing), but cannot dynamically layer runtime policies (VAT, loyalty discounts).               | Base strategy is wrapped dynamically by **Decorators** without modifying core pricing algorithms.                      |
| **Decorator**    | Wraps pricing behavior flexibly, but cannot execute transactional state transitions or rollback operations.                                              | Feeds calculated pricing into an undoable **Command** execution boundary.                                              |
| **State**        | Governs valid state transitions (`Draft -> Paid -> Shipped`), but directly invoking third-party services inside states creates toxic coupling.           | State transitions only alter domain status; side effects are triggered externally via domain events and **Observers**. |
| **Command**      | Encapsulates mutations and enables atomic rollback (`undo`), but without an event bus it must hardcode dependencies to downstream services.              | Executes state transitions and publishes domain events to an **Observer** event publisher.                             |
| **Observer**     | Decouples inventory and email notifications from core logic, but requires a coordination boundary to ensure events fire only after successful execution. | Subscribes to events triggered specifically by executed **Commands**.                                                  |
| **Facade**       | Hides subsystem complexity, but without structured patterns behind it, degenerates into an unmaintainable "God Object".                                  | Exposes **two simple methods** (`placeOrder` and `cancelOrder`), delegating to the 6 underlying patterns.              |


## Architecture & Structural Collaboration

The architecture ensures strict single-direction dependencies:

```mermaid
classDiagram
    direction TB

    class OrderFulfillmentFacade {
        -publisher: OrderEventPublisher
        -inventoryObserver: InventoryReservationObserver
        -emailObserver: EmailNotifierObserver
        +placeOrder(order, options) Order
        +cancelOrder(orderId) boolean
    }

    class OrderBuilder {
        +withId(id)
        +withCustomerEmail(email)
        +addItem(item)
        +build() Order
    }

    class Order {
        +id: string
        +customerEmail: string
        +items: OrderItem[]
        +totalPrice: double
        +state: OrderState
        +subtotal() double
        +pay()
        +ship()
        +cancel()
    }

    class PricingStrategy {
        <<interface>>
        +calculate(order) double
    }

    class StandardPricingStrategy {
        +calculate(order) double
    }

    class PremiumPricingStrategy {
        +discountPercentage: double
        +calculate(order) double
    }

    class TaxDecorator {
        -wrapped: PricingStrategy
        +taxRate: double
        +calculate(order) double
    }

    class DiscountDecorator {
        -wrapped: PricingStrategy
        +discountPercentage: double
        +calculate(order) double
    }

    class OrderState {
        <<interface>>
        +status: OrderStatus
        +pay(context)
        +ship(context)
        +cancel(context)
    }

    class DraftState
    class PaidState
    class ShippedState
    class CancelledState

    class OrderCommand {
        <<interface>>
        +execute() boolean
        +undo() boolean
    }

    class SubmitOrderCommand {
        -order: Order
        -pricingStrategy: PricingStrategy
        -publisher: OrderEventPublisher
        +execute() boolean
        +undo() boolean
    }

    class CancelOrderCommand {
        -order: Order
        -publisher: OrderEventPublisher
        +execute() boolean
        +undo() boolean
    }

    class OrderEventPublisher {
        -observers: OrderObserver[]
        +subscribe(observer)
        +notify(event)
    }

    class InventoryReservationObserver {
        +onEvent(event)
        +isOrderReserved(orderId) boolean
    }

    class EmailNotifierObserver {
        +onEvent(event)
        +getEmailsFor(email) SentEmail[]
    }

    OrderFulfillmentFacade --> OrderBuilder : receives Order
    OrderFulfillmentFacade --> PricingStrategy : configures
    OrderFulfillmentFacade --> OrderCommand : creates & executes
    OrderFulfillmentFacade --> OrderEventPublisher : coordinates

    PricingStrategy <|.. StandardPricingStrategy
    PricingStrategy <|.. PremiumPricingStrategy
    PricingStrategy <|.. TaxDecorator
    PricingStrategy <|.. DiscountDecorator
    TaxDecorator o--> PricingStrategy : wraps
    DiscountDecorator o--> PricingStrategy : wraps

    OrderState <|.. DraftState
    OrderState <|.. PaidState
    OrderState <|.. ShippedState
    OrderState <|.. CancelledState
    Order *--> OrderState

    OrderCommand <|.. SubmitOrderCommand
    OrderCommand <|.. CancelOrderCommand
    SubmitOrderCommand --> Order : mutates
    SubmitOrderCommand --> PricingStrategy : queries
    SubmitOrderCommand --> OrderEventPublisher : notifies
    CancelOrderCommand --> Order : mutates
    CancelOrderCommand --> OrderEventPublisher : notifies

    OrderEventPublisher o--> InventoryReservationObserver
    OrderEventPublisher o--> EmailNotifierObserver
```


## Lifecycle Sequence Diagrams

### 1. Placing an Order (`placeOrder`)

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Facade as OrderFulfillmentFacade
    participant Strategy as PricingStrategy & Decorators
    participant Command as SubmitOrderCommand
    participant Order as Order Aggregate
    participant State as DraftState -> PaidState
    participant Publisher as OrderEventPublisher
    participant Inventory as InventoryObserver
    participant Email as EmailNotifierObserver

    Client->>Facade: placeOrder(order, options)
    Facade->>Strategy: calculate(order)
    Note over Strategy: Standard/Premium Strategy<br/>+ DiscountDecorator<br/>+ TaxDecorator
    Strategy-->>Facade: finalPrice
    Facade->>Command: new SubmitOrderCommand(order, strategy, publisher)
    Facade->>Command: execute()
    Command->>Order: setTotalPrice(finalPrice)
    Command->>Order: pay()
    Order->>State: pay(order)
    State-->>Order: transition to PaidState
    Command->>Publisher: notify(ORDER_PLACED)
    Publisher->>Inventory: onEvent(ORDER_PLACED)
    Note over Inventory: Reserve product SKUs
    Publisher->>Email: onEvent(ORDER_PLACED)
    Note over Email: Send order confirmation
    Command-->>Facade: success (true)
    Facade-->>Client: fulfilled Order (Status: PAID)
```

### 2. Cancelling an Order (`cancelOrder`)

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Facade as OrderFulfillmentFacade
    participant Command as CancelOrderCommand
    participant Order as Order Aggregate
    participant State as PaidState -> CancelledState
    participant Publisher as OrderEventPublisher
    participant Inventory as InventoryObserver
    participant Email as EmailNotifierObserver

    Client->>Facade: cancelOrder(orderId)
    Facade->>Command: new CancelOrderCommand(order, publisher)
    Facade->>Command: execute()
    Command->>Order: cancel()
    Order->>State: cancel(order)
    State-->>Order: transition to CancelledState
    Command->>Publisher: notify(ORDER_CANCELLED)
    Publisher->>Inventory: onEvent(ORDER_CANCELLED)
    Note over Inventory: Release product reservations
    Publisher->>Email: onEvent(ORDER_CANCELLED)
    Note over Email: Send cancellation email
    Command-->>Facade: success (true)
    Facade-->>Client: true (Cancelled)
```


## When to Use & When NOT to Use

### When to Use
- **Complex Transaction Lifecycles**: Multi-step workflows (e.g. e-commerce orders, insurance claims, booking engines) requiring strict invariant validation, reversible mutations, and side-effect dispatching.
- **Dynamic Pricing & Billing Pipelines**: Systems where base pricing must be layered with discounts, taxes, surcharges, and currency rules without modifying core domain models.
- **Auditable State Transitions**: Domain models that must enforce explicit, legal state progressions (`Draft -> Paid -> Shipped`) while isolating notification and inventory subsystems.

### When NOT to Use
- **Simple CRUD Applications**: If order records are simply written to a database without complex lifecycle validation or side effects (violates YAGNI).
- **Asynchronous Microservice Choreography**: When steps execute across separate microservices via asynchronous message queues, prefer Sagas or distributed workflow orchestrators over an in-process Facade.


## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
import {
  OrderBuilder,
  OrderFulfillmentFacade,
} from './synergies/order_fulfillment/index.js';

// 1. Builder constructs aggregate with invariant checks
const order = new OrderBuilder()
  .withId('ord-101')
  .withCustomerEmail('buyer@example.com')
  .addItem('sku-monitor', '4K Monitor', 300.0, 1)
  .addItem('sku-cable', 'Thunderbolt Cable', 20.0, 2)
  .build();

// 2. Facade orchestrates Strategy, Decorators, State, Command, & Observers
const facade = new OrderFulfillmentFacade();

// Method 1: placeOrder
const fulfilled = facade.placeOrder(order, {
  isPremium: true,       // PremiumPricingStrategy (-10%)
  discountRate: 0.10,    // DiscountDecorator (-10%)
  taxRate: 0.10,         // TaxDecorator (+10%)
});

console.log(fulfilled.status);     // 'PAID'
console.log(fulfilled.totalPrice); // 302.94

// Observers reacted automatically
console.log(facade.getInventoryObserver().isOrderReserved('ord-101')); // true
console.log(facade.getEmailObserver().getEmailsFor('buyer@example.com')); // [Confirmation]

// Method 2: cancelOrder
facade.cancelOrder('ord-101');
console.log(fulfilled.status);     // 'CANCELLED'
console.log(facade.getInventoryObserver().isOrderReserved('ord-101')); // false
```

</TabItem>
<TabItem value="go" label="Go">

```go
package main

import (
	"fmt"
	orderfulfillment "pattern/pkg/synergies/order_fulfillment"
)

func main() {
	// 1. Builder constructs aggregate (MustAddItem enables fluent chaining; AddItem returns (*OrderBuilder, error))
	order, _ := orderfulfillment.NewOrderBuilder().
		WithID("ord-101").
		WithCustomerEmail("buyer@example.com").
		MustAddItem("sku-monitor", "4K Monitor", 300.0, 1).
		MustAddItem("sku-cable", "Thunderbolt Cable", 20.0, 2).
		Build()

	// 2. Facade orchestrates the full pipeline
	facade := orderfulfillment.NewOrderFulfillmentFacade()

	// Method 1: PlaceOrder
	fulfilled, _ := facade.PlaceOrder(order, &orderfulfillment.FulfillmentOptions{
		IsPremium:    true,
		DiscountRate: 0.10,
		TaxRate:      0.10,
	})

	fmt.Printf("Status: %s, Price: %.2f\n", fulfilled.Status(), fulfilled.TotalPrice)
	// Output: Status: PAID, Price: 302.94

	// Method 2: CancelOrder
	_ = facade.CancelOrder("ord-101")
	fmt.Printf("Status after cancel: %s\n", fulfilled.Status())
	// Output: Status after cancel: CANCELLED
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from design_patterns.synergies.order_fulfillment import (
    OrderBuilder,
    OrderFulfillmentFacade,
    OrderStatus,
)

# 1. Builder constructs aggregate
order = (
    OrderBuilder()
    .with_id("ord-101")
    .with_customer_email("buyer@example.com")
    .add_item("sku-monitor", "4K Monitor", 300.0, 1)
    .add_item("sku-cable", "Thunderbolt Cable", 20.0, 2)
    .build()
)

# 2. Facade orchestrates 7 patterns via 2 simple methods
facade = OrderFulfillmentFacade()

# Method 1: place_order
fulfilled = facade.place_order(
    order,
    is_premium=True,
    discount_rate=0.10,
    tax_rate=0.10,
)

assert fulfilled.status == OrderStatus.PAID
assert fulfilled.total_price == 302.94
assert facade.inventory_observer.is_order_reserved("ord-101") is True

# Method 2: cancel_order
facade.cancel_order("ord-101")
assert fulfilled.status == OrderStatus.CANCELLED
assert facade.inventory_observer.is_order_reserved("ord-101") is False
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use design_patterns_rust::synergies::order_fulfillment::{
    OrderBuilder, OrderFulfillmentFacade, FulfillmentOptions, OrderStatus
};

fn main() -> Result<(), String> {
    // 1. Builder constructs aggregate
    let order = OrderBuilder::new()
        .with_id("ord-101")
        .with_customer_email("buyer@example.com")
        .add_item("sku-monitor", "4K Monitor", 300.0, 1)?
        .add_item("sku-cable", "Thunderbolt Cable", 20.0, 2)?
        .build()?;

    // 2. Facade orchestrates the pipeline
    let mut facade = OrderFulfillmentFacade::new();

    // Method 1: place_order
    let fulfilled = facade.place_order(order, Some(FulfillmentOptions {
        is_premium: true,
        discount_rate: 0.10,
        tax_rate: 0.10,
    }))?;

    assert_eq!(fulfilled.status(), OrderStatus::Paid);
    assert_eq!(fulfilled.total_price, 302.94);

    // Method 2: cancel_order
    facade.cancel_order("ord-101")?;
    let cancelled = facade.get_order("ord-101").unwrap();
    assert_eq!(cancelled.status(), OrderStatus::Cancelled);

    Ok(())
}
```

> **Idiomatic Rust Trade-off (Enum-Based State):** Unlike the OOP implementations that model `OrderState` as polymorphic classes (`DraftState`, `PaidState`, `ShippedState`, `CancelledState`), the Rust implementation in [`models.rs`][1] stores `state: OrderStatus` as a closed `enum` and handles transitions via exhaustive `match` expressions inside `Order::pay`, `Order::ship`, and `Order::cancel`. This avoids `Box<dyn OrderState>` heap allocations and borrow-checker friction when mutating `Order` during a transition, and gives compile-time exhaustiveness guarantees. The trade-off is that adding a new lifecycle state requires updating the `match` arms in `Order` rather than introducing an independent state type.

</TabItem>
<TabItem value="java" label="Java">

```java
import com.designpattern.synergies.order_fulfillment.*;

public class App {
    public static void main(String[] args) {
        // 1. Builder pattern constructs aggregate
        Order order = new OrderBuilder()
                .withId("ord-101")
                .withCustomerEmail("buyer@example.com")
                .addItem("sku-monitor", "4K Monitor", 300.0, 1)
                .addItem("sku-cable", "Thunderbolt Cable", 20.0, 2)
                .build();

        // 2. Facade orchestrates the 7 patterns
        OrderFulfillmentFacade facade = new OrderFulfillmentFacade();

        // Method 1: placeOrder
        Order fulfilled = facade.placeOrder(order, true, 0.10, 0.10);
        System.out.println(fulfilled.getStatus());    // PAID
        System.out.println(fulfilled.getTotalPrice()); // 302.94

        // Method 2: cancelOrder
        facade.cancelOrder("ord-101");
        System.out.println(fulfilled.getStatus());    // CANCELLED
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import com.designpattern.synergies.order_fulfillment.*

fun main() {
    // 1. Idiomatic Builder pattern
    val order = OrderBuilder()
        .withId("ord-101")
        .withCustomerEmail("buyer@example.com")
        .addItem("sku-monitor", "4K Monitor", 300.0, 1)
        .addItem("sku-cable", "Thunderbolt Cable", 20.0, 2)
        .build()

    // 2. Facade orchestrates the 7 patterns
    val facade = OrderFulfillmentFacade()

    // Method 1: placeOrder
    val fulfilled = facade.placeOrder(
        order,
        FulfillmentOptions(isPremium = true, discountRate = 0.10, taxRate = 0.10)
    )
    println(fulfilled.status)     // PAID
    println(fulfilled.totalPrice) // 302.94

    // Method 2: cancelOrder
    facade.cancelOrder("ord-101")
    println(fulfilled.status)     // CANCELLED
}
```

</TabItem>
</Tabs>

### Source & Test Files on GitHub

| Language       | Entry Point / Facade                                                                                                                                                                        | Builder / State                                                                                                                                                                                                                                                                                                                              | Tests                                                                                                                                                                 |
| :------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **TypeScript** | [`order-fulfillment-facade.ts`][2]                       | [`order-builder.ts`][3], [`order-state.ts`][4]                                                 | [`order-fulfillment.test.ts`][5]     |
| **Go**         | [`facade.go`][6]                                                                   | [`builder.go`][7], [`state.go`][8]                                                                                         | [`order_fulfillment_test.go`][9]             |
| **Python**     | [`facade.py`][10]                                               | [`builder.py`][11], [`states.py`][12]                                               | [`test_synergy_order_fulfillment.py`][13]                   |
| **Rust**       | [`facade.rs`][14]                                                                 | [`models.rs`][1]                                                                                                                                                                                                                  | [`mod.rs`][15]                                                 |
| **Java**       | [`OrderFulfillmentFacade.java`][16] | [`OrderBuilder.java`][17], [`OrderState.java`][18] | [`OrderFulfillmentTest.java`][19] |
| **Kotlin**     | [`OrderFulfillmentFacade.kt`][20] | [`OrderModels.kt`][21], [`OrderState.kt`][22]   | [`OrderFulfillmentTest.kt`][23] |


## Architectural Verification Matrix

| Pattern Component | Primary Role in Engine                                                       | Interface / Boundary                                                             |
| :---------------- | :--------------------------------------------------------------------------- | :------------------------------------------------------------------------------- |
| **Builder**       | Validates structure and aggregates items prior to processing.                | `OrderBuilder` -> `Order`                                                        |
| **Strategy**      | Pluggable algorithm for baseline pricing tiers.                              | `PricingStrategy` (`Standard`, `Premium`)                                        |
| **Decorator**     | Composable wrapping of strategies for tax and promotional discounts.         | `TaxDecorator`, `DiscountDecorator`                                              |
| **State**         | Enforces lifecycle transitions (`Draft -> Paid -> Shipped -> Cancelled`).    | `OrderState` -> `Order.pay()`, `ship()`, `cancel()`                              |
| **Command**       | Encapsulates state mutations with bidirectional `execute()` and `undo()`.    | `SubmitOrderCommand`, `CancelOrderCommand`                                       |
| **Observer**      | Decouples external reactions (inventory reservation, email notifications).   | `OrderEventPublisher` -> `InventoryReservationObserver`, `EmailNotifierObserver` |
| **Facade**        | Unified client API concealing internal subsystem mechanics behind 2 methods. | `placeOrder()`, `cancelOrder()`                                                  |


## Further Reading & References

- Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software* (GoF, Addison-Wesley, 1994)
- [Refactoring.Guru, Design Patterns Catalog][24]
- [Martin Fowler, Patterns of Enterprise Application Architecture][25]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/synergies/order_fulfillment/models.rs
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/synergies/order_fulfillment/order-fulfillment-facade.ts
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/synergies/order_fulfillment/order-builder.ts
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/synergies/order_fulfillment/order-state.ts
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/synergies/order_fulfillment/order-fulfillment.test.ts
[6]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/facade.go
[7]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/builder.go
[8]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/state.go
[9]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/order_fulfillment_test.go
[10]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/synergies/order_fulfillment/facade.py
[11]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/synergies/order_fulfillment/builder.py
[12]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/synergies/order_fulfillment/states.py
[13]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/tests/test_synergy_order_fulfillment.py
[14]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/synergies/order_fulfillment/facade.rs
[15]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/synergies/order_fulfillment/mod.rs
[16]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderFulfillmentFacade.java
[17]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderBuilder.java
[18]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderState.java
[19]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/test/java/com/designpattern/synergies/OrderFulfillmentTest.java
[20]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderFulfillmentFacade.kt
[21]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderModels.kt
[22]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderState.kt
[23]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/test/kotlin/com/designpattern/synergies/OrderFulfillmentTest.kt
[24]: https://refactoring.guru/design-patterns
[25]: https://martinfowler.com/eaaCatalog/
