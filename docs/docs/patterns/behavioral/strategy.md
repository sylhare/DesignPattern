---
id: strategy
title: Strategy Pattern
sidebar_label: Strategy
description: Behavioral pattern defining a family of algorithms, encapsulating each one, and making them interchangeable at runtime.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Strategy Pattern

The **Strategy Pattern** is a behavioral design pattern that defines a family of algorithms, encapsulates each one, and makes them interchangeable. Strategy lets the algorithm vary independently from clients that use it.

---

## Problem Solved & Intent

### Real-World Analogy

Think of getting to the airport. You can take a taxi, ride the subway, or cycle—all reach the same destination, but each trades off time, cost, and comfort differently. You pick the transport option that fits your current trip without changing your destination.

When a class needs to execute an operation in various ways (e.g. shipping calculation, routing paths, sorting algorithms, payment processing), embedding all algorithm variants into a single class with `if-else` or `switch` statements creates code rot. Extending or tuning an algorithm risks regressions across other variants.

The Strategy pattern solves this by:
- Extracting the algorithms into separate classes called *Strategies*.
- Defining a common strategy interface (`ShippingStrategy`).
- Allowing the context class (`ShippingCostCalculator`) to hold a reference to a strategy and delegate work to it.
- Permitting clients to swap strategies dynamically at runtime.

---

## Structural Diagram

```mermaid
classDiagram
    class ShippingCostCalculator {
        -strategy: ShippingStrategy
        +setStrategy(strategy: ShippingStrategy)
        +calculateCost(weightKg: float) float
    }

    class ShippingStrategy {
        <<interface>>
        +calculate(weightKg: float) float
    }

    class StandardShippingStrategy {
        +calculate(weightKg: float) float
    }

    class ExpressShippingStrategy {
        +calculate(weightKg: float) float
    }

    class OvernightShippingStrategy {
        +calculate(weightKg: float) float
    }

    ShippingCostCalculator o--> ShippingStrategy : uses
    ShippingStrategy <|.. StandardShippingStrategy
    ShippingStrategy <|.. ExpressShippingStrategy
    ShippingStrategy <|.. OvernightShippingStrategy
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to use different variants of an algorithm within an object and be able to switch from one algorithm to another during runtime.
- When you have a lot of similar classes that only differ in the way they execute some behavior.
- When you need to isolate business logic of an algorithm from implementation details of other algorithms.

### When NOT to Use
- When you only have a couple of algorithms that rarely change (a simple function argument or closure is simpler).
- When clients do not need to be aware of the differences between algorithms.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`typescript/src/patterns/behavioral/strategy.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/behavioral/strategy.ts)

```typescript
export interface ShippingStrategy {
  calculate(weightKg: number): number;
}

export class StandardShippingStrategy implements ShippingStrategy {
  calculate(weightKg: number): number { return Math.max(5.0, weightKg * 1.5); }
}

export class ExpressShippingStrategy implements ShippingStrategy {
  calculate(weightKg: number): number { return Math.max(10.0, weightKg * 3.0); }
}
// ... OvernightShippingStrategy in source

export class ShippingCostCalculator {
  constructor(private strategy: ShippingStrategy) {}
  setStrategy(strategy: ShippingStrategy): void { this.strategy = strategy; }
  calculateCost(weightKg: number): number { return this.strategy.calculate(weightKg); }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`go/pkg/patterns/behavioral/strategy.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/behavioral/strategy.go)

```go
package patterns

import "math"

type ShippingStrategy interface {
	Calculate(weightKg float64) float64
}

type StandardShippingStrategy struct{}
func (s *StandardShippingStrategy) Calculate(weightKg float64) float64 {
	return math.Max(5.0, weightKg*1.5)
}

type ExpressShippingStrategy struct{}
func (e *ExpressShippingStrategy) Calculate(weightKg float64) float64 {
	return math.Max(10.0, weightKg*3.0)
}

type ShippingCostCalculator struct{ strategy ShippingStrategy }

func NewShippingCostCalculator(s ShippingStrategy) *ShippingCostCalculator {
	return &ShippingCostCalculator{strategy: s}
}
func (c *ShippingCostCalculator) SetStrategy(s ShippingStrategy) { c.strategy = s }
func (c *ShippingCostCalculator) CalculateCost(weightKg float64) float64 {
	return c.strategy.Calculate(weightKg)
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`python/src/design_patterns/patterns/behavioral/strategy.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/behavioral/strategy.py)

```python
from abc import ABC, abstractmethod

class ShippingStrategy(ABC):
    @abstractmethod
    def calculate(self, weight_kg: float) -> float: pass

class StandardShippingStrategy(ShippingStrategy):
    def calculate(self, weight_kg: float) -> float:
        return max(5.0, weight_kg * 1.5)

class ExpressShippingStrategy(ShippingStrategy):
    def calculate(self, weight_kg: float) -> float:
        return max(10.0, weight_kg * 3.0)

class ShippingCostCalculator:
    def __init__(self, strategy: ShippingStrategy) -> None:
        self._strategy = strategy

    def set_strategy(self, strategy: ShippingStrategy) -> None:
        self._strategy = strategy

    def calculate_cost(self, weight_kg: float) -> float:
        return self._strategy.calculate(weight_kg)
```

</TabItem>
<TabItem value="rust" label="Rust">

> Source: [`rust/src/patterns/behavioral/strategy.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/behavioral/strategy.rs)

```rust
pub trait ShippingStrategy: Send + Sync {
    fn calculate(&self, weight_kg: f64) -> f64;
}

pub struct StandardShippingStrategy;
impl ShippingStrategy for StandardShippingStrategy {
    fn calculate(&self, weight_kg: f64) -> f64 { (weight_kg * 1.5).max(5.0) }
}

pub struct ExpressShippingStrategy;
impl ShippingStrategy for ExpressShippingStrategy {
    fn calculate(&self, weight_kg: f64) -> f64 { (weight_kg * 3.0).max(10.0) }
}

pub struct ShippingCostCalculator {
    strategy: Box<dyn ShippingStrategy>,
}

impl ShippingCostCalculator {
    pub fn new(strategy: Box<dyn ShippingStrategy>) -> Self { Self { strategy } }
    pub fn set_strategy(&mut self, strategy: Box<dyn ShippingStrategy>) { self.strategy = strategy; }
    pub fn calculate_cost(&self, weight_kg: f64) -> f64 { self.strategy.calculate(weight_kg) }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/strategy/StrategyDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/strategy/StrategyDemo.java)

```java
public interface ShippingStrategy {
    double calculate(double weightKg);
}

public class StandardShippingStrategy implements ShippingStrategy {
    public double calculate(double weightKg) { return Math.max(5.0, weightKg * 1.5); }
}

public class ShippingCostCalculator {
    private ShippingStrategy strategy;
    public ShippingCostCalculator(ShippingStrategy s) { this.strategy = s; }
    public void setStrategy(ShippingStrategy s) { this.strategy = s; }
    public double calculateCost(double weightKg) { return strategy.calculate(weightKg); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
fun interface ShippingStrategy {
    fun calculate(weightKg: Double): Double
}

val standardShipping = ShippingStrategy { weight -> maxOf(5.0, weight * 1.5) }
val expressShipping = ShippingStrategy { weight -> maxOf(10.0, weight * 3.0) }

class ShippingCostCalculator(var strategy: ShippingStrategy) {
    fun calculateCost(weightKg: Double): Double = strategy.calculate(weightKg)
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Strategy](https://refactoring.guru/design-patterns/strategy).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Strategy, p. 315).
