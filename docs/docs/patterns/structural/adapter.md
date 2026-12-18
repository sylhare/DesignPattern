---
id: adapter
title: Adapter Pattern
sidebar_label: Adapter
description: Structural pattern allowing objects with incompatible interfaces to collaborate.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Adapter Pattern

The **Adapter Pattern** (also known as *Wrapper*) is a structural design pattern that allows incompatible interfaces to work together by converting the interface of one class into an interface that clients expect.

---

## Problem Solved & Intent

### Real-World Analogy

A travel power adapter lets a US two-prong plug draw power from a European wall socket without rewiring the laptop or replacing the wall outlet. It sits between two incompatible shapes and translates one physical interface into the other.

When integrating third-party SDKs, legacy systems, or refactored domain libraries, their APIs often do not match your application's domain interfaces. For instance, your billing domain expects `PaymentProcessor.pay(amountInDollars: number)`, but a third-party gateway requires `StripeService.charge(amountInCents: number)`.

The Adapter solves this by:
- Wrapping the incompatible service (*Adaptee*).
- Implementing the standard target interface (*Target*).
- Translating method signatures, parameters, and return types transparently without modifying either legacy code or client code.

---

## Structural Diagram

```mermaid
classDiagram
    class PaymentProcessor {
        <<interface>>
        +pay(amountInDollars: float) string
    }

    class StripePaymentAdapter {
        -stripeService: LegacyStripeService
        +pay(amountInDollars: float) string
    }

    class LegacyStripeService {
        +charge(amountInCents: int) string
    }

    PaymentProcessor <|.. StripePaymentAdapter
    StripePaymentAdapter o--> LegacyStripeService : translates & delegates
```

---

## When to Use & When NOT to Use

### When to Use
- When integrating legacy or 3rd-party code whose interface is incompatible with your system.
- When creating reusable abstractions over multiple vendor APIs with varying conventions.
- In Hexagonal Architecture (Ports and Adapters) to isolate domain ports from secondary external drivers.

### When NOT to Use
- When you control both interfaces and can refactor them to conform to a shared standard directly.
- When the conceptual mismatch is so severe that simple parameter mapping produces fragile runtime hacks.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface PaymentProcessor { pay(amountInDollars: number): string; }

export class StripePaymentAdapter implements PaymentProcessor {
  constructor(private readonly stripeService: LegacyStripeService) {}

  pay(amountInDollars: number): string {
    return this.stripeService.charge(Math.round(amountInDollars * 100));
  }
}
// ... LegacyStripeService with charge(amountInCents: number)
```

</TabItem>
<TabItem value="go" label="Go">

```go
type PaymentProcessor interface { Pay(amountInDollars float64) string }

type StripePaymentAdapter struct { stripeService *LegacyStripeService }

func (a *StripePaymentAdapter) Pay(amountInDollars float64) string {
	return a.stripeService.Charge(int(math.Round(amountInDollars * 100)))
}
// ... LegacyStripeService with Charge(cents int)
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount_in_dollars: float) -> str: ...

class StripePaymentAdapter(PaymentProcessor):
    def __init__(self, stripe_service: LegacyStripeService) -> None:
        self._stripe_service = stripe_service

    def pay(self, amount_in_dollars: float) -> str:
        return self._stripe_service.charge(int(round(amount_in_dollars * 100)))
# ... LegacyStripeService with charge(amount_in_cents: int)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait PaymentProcessor { fn pay(&self, amount_dollars: f64) -> String; }

pub struct StripePaymentAdapter { service: LegacyStripeService }

impl PaymentProcessor for StripePaymentAdapter {
    fn pay(&self, amount_dollars: f64) -> String {
        self.service.charge_cents((amount_dollars * 100.0).round() as u64)
    }
}
// ... LegacyStripeService with charge_cents(&self, cents: u64)
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface PaymentProcessor { String pay(double amountInDollars); }

public class StripePaymentAdapter implements PaymentProcessor {
    private final LegacyStripeService stripeService;
    public StripePaymentAdapter(LegacyStripeService service) { this.stripeService = service; }

    @Override
    public String pay(double amountInDollars) {
        return stripeService.charge((int) Math.round(amountInDollars * 100));
    }
}
// ... LegacyStripeService with charge(int amountInCents)
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface PaymentProcessor { fun pay(amountInDollars: Double): String }

class StripePaymentAdapter(
    private val stripeService: LegacyStripeService,
) : PaymentProcessor {
    override fun pay(amountInDollars: Double): String =
        stripeService.charge((amountInDollars * 100).toInt())
}
// ... LegacyStripeService with charge(amountInCents: Int)
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/structural/adapter.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/structural/adapter.ts)
- **Go**: [`go/pkg/patterns/structural/adapter.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/structural/adapter.go)
- **Python**: [`python/src/design_patterns/patterns/structural/adapter.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/structural/adapter.py)
- **Rust**: [`rust/src/patterns/structural/adapter.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/structural/adapter.rs)
- **Java**: [`CartridgeAdapter.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/Adapter/CartridgeAdapter.java), [`AdapterDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/Adapter/AdapterDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Adapter](https://refactoring.guru/design-patterns/adapter)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 139-150.
- [Java SE API: `InputStreamReader`](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/io/InputStreamReader.html) (adapts a byte stream to a character stream)
