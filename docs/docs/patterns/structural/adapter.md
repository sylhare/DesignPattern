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
export interface PaymentProcessor {
  pay(amountInDollars: number): string;
}

export class LegacyStripeService {
  charge(amountInCents: number): string {
    return `Charged ${amountInCents} cents via LegacyStripeService`;
  }
}

export class StripePaymentAdapter implements PaymentProcessor {
  constructor(private readonly stripeService: LegacyStripeService) {}

  pay(amountInDollars: number): string {
    const cents = Math.round(amountInDollars * 100);
    return this.stripeService.charge(cents);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import (
	"fmt"
	"math"
)

type PaymentProcessor interface {
	Pay(amountInDollars float64) string
}

type LegacyStripeService struct{}

func (s *LegacyStripeService) Charge(cents int) string {
	return fmt.Sprintf("Charged %d cents via LegacyStripeService", cents)
}

type StripePaymentAdapter struct {
	stripeService *LegacyStripeService
}

func NewStripePaymentAdapter(service *LegacyStripeService) *StripePaymentAdapter {
	return &StripePaymentAdapter{stripeService: service}
}

func (a *StripePaymentAdapter) Pay(amountInDollars float64) string {
	cents := int(math.Round(amountInDollars * 100))
	return a.stripeService.Charge(cents)
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount_in_dollars: float) -> str: pass

class LegacyStripeService:
    def charge(self, amount_in_cents: int) -> str:
        return f"Charged {amount_in_cents} cents via LegacyStripeService"

class StripePaymentAdapter(PaymentProcessor):
    def __init__(self, stripe_service: LegacyStripeService) -> None:
        self._stripe_service = stripe_service

    def pay(self, amount_in_dollars: float) -> str:
        cents = int(round(amount_in_dollars * 100))
        return self._stripe_service.charge(cents)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait PaymentProcessor {
    fn pay(&self, amount_dollars: f64) -> String;
}

pub struct LegacyStripeService;
impl LegacyStripeService {
    pub fn charge_cents(&self, cents: u64) -> String {
        format!("Charged {} cents via LegacyStripeService", cents)
    }
}

pub struct StripePaymentAdapter {
    service: LegacyStripeService,
}

impl StripePaymentAdapter {
    pub fn new(service: LegacyStripeService) -> Self { Self { service } }
}

impl PaymentProcessor for StripePaymentAdapter {
    fn pay(&self, amount_dollars: f64) -> String {
        let cents = (amount_dollars * 100.0).round() as u64;
        self.service.charge_cents(cents)
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface PaymentProcessor {
    String pay(double amountInDollars);
}

public class LegacyStripeService {
    public String charge(int amountInCents) {
        return "Charged " + amountInCents + " cents via LegacyStripeService";
    }
}

public class StripePaymentAdapter implements PaymentProcessor {
    private final LegacyStripeService stripeService;

    public StripePaymentAdapter(LegacyStripeService service) {
        this.stripeService = service;
    }

    @Override
    public String pay(double amountInDollars) {
        int cents = (int) Math.round(amountInDollars * 100);
        return stripeService.charge(cents);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface PaymentProcessor {
    fun pay(amountInDollars: Double): String
}

class LegacyStripeService {
    fun charge(amountInCents: Int): String =
        "Charged $amountInCents cents via LegacyStripeService"
}

class StripePaymentAdapter(
    private val stripeService: LegacyStripeService
) : PaymentProcessor {
    override fun pay(amountInDollars: Double): String {
        val cents = (amountInDollars * 100).toInt()
        return stripeService.charge(cents)
    }
}
```

</TabItem>
</Tabs>
