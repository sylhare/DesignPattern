---
id: code-reduction-yagni
title: Code Reduction & YAGNI
sidebar_label: Code Reduction & YAGNI
description: Lean software design techniques, eliminating defensive bloat, early returns, parameter objects, and replacing conditionals with polymorphism.
---

# Code Reduction & YAGNI

**YAGNI** (*You Aren't Gonna Need It*) and **Code Reduction** principles focus on building only what is immediately required while maximizing code clarity, maintainability, and signal-to-noise ratio.

```mermaid
flowchart LR
    A[Bloat & Speculation] -->|YAGNI| B[Essential Domain Logic]
    C[Deep Nested Conditionals] -->|Early Returns| D[Flat Linear Flow]
    E[Monster Argument Lists] -->|Parameter Objects| F[Cohesive Typed Models]
    G[Branching Type Checks] -->|Polymorphism| H[Extensible Strategies]
```

---

## 1. Early Returns & Guard Clauses

Nested `if-else` ladders produce cognitive strain ("arrow anti-pattern"). Flatten execution flow by verifying prerequisites immediately and returning early.

### Before: Arrow Anti-Pattern
```typescript
function processPayment(user: User, amount: number): boolean {
  if (user != null) {
    if (user.isActive) {
      if (amount > 0) {
        if (user.wallet.balance >= amount) {
          user.wallet.balance -= amount;
          return true;
        } else {
          return false;
        }
      } else {
        return false;
      }
    } else {
      return false;
    }
  } else {
    return false;
  }
}
```

### After: Linear Guard Clauses
```typescript
function processPayment(user: User | null, amount: number): boolean {
  if (!user || !user.isActive || amount <= 0) {
    return false;
  }
  if (user.wallet.balance < amount) {
    return false;
  }

  user.wallet.balance -= amount;
  return true;
}
```

---

## 2. Replacing Conditionals with Polymorphism

When branching logic repeatedly inspects object types, introduce polymorphic dispatch or the Strategy pattern.

### Before: Branching Smell
```python
def calculate_shipping(parcel: Parcel) -> float:
    if parcel.delivery_tier == "STANDARD":
        return 5.0 + parcel.weight * 1.2
    elif parcel.delivery_tier == "EXPRESS":
        return 12.0 + parcel.weight * 2.5
    elif parcel.delivery_tier == "OVERNIGHT":
        return 25.0 + parcel.weight * 4.0
    raise ValueError(f"Unknown tier: {parcel.delivery_tier}")
```

### After: Polymorphic Strategy
```python
from abc import ABC, abstractmethod

class ShippingStrategy(ABC):
    @abstractmethod
    def calculate(self, weight: float) -> float:
        raise NotImplementedError

class StandardShipping(ShippingStrategy):
    def calculate(self, weight: float) -> float:
        return 5.0 + weight * 1.2

class ExpressShipping(ShippingStrategy):
    def calculate(self, weight: float) -> float:
        return 12.0 + weight * 2.5

class OvernightShipping(ShippingStrategy):
    def calculate(self, weight: float) -> float:
        return 25.0 + weight * 4.0
```

---

## 3. Parameter Objects

Functions taking 4+ primitive parameters often hide a missing domain concept. Group cohesive parameters into immutable structures.

### Before: Primitive Obsession
```go
func SearchFlights(origin string, destination string, departureDate time.Time, returnDate time.Time, passengers int, cabinClass string) ([]Flight, error) {
    // 6 disconnected arguments
}
```

### After: Typed Parameter Object
```go
type FlightSearchQuery struct {
    Origin        string
    Destination   string
    DepartureDate time.Time
    ReturnDate    time.Time
    Passengers    int
    CabinClass    string
}

func SearchFlights(query FlightSearchQuery) ([]Flight, error) {
    // Cohesive, extensible, self-documenting
}
```

---

## 4. Result Monads vs. Exception Abuse

Exceptions should represent exceptional situations, not expected business alternatives (such as "user not found" or "validation error"). Use `Result<T, E>` or idiomatic tuple returns.

### TypeScript Result Type
```typescript
export type Result<T, E> =
  | { ok: true; value: T }
  | { ok: false; error: E };

export const Ok = <T>(value: T): Result<T, never> => ({ ok: true, value });
export const Err = <E>(error: E): Result<never, E> => ({ ok: false, error });

// Application usage without try/catch overhead
function parseAge(input: string): Result<number, string> {
  const age = Number(input);
  if (isNaN(age) || age < 0) {
    return Err("Age must be a positive integer.");
  }
  return Ok(age);
}
```

---

## 5. Lean Software Invariants

| Principle | Practice | Anti-Pattern to Eliminate |
| :--- | :--- | :--- |
| **YAGNI** | Implement features only when required by current specs. | Premature extension hooks, speculative generic layers. |
| **KISS** | Prefer the simplest solution that fulfills all test cases. | Wrapper sprawl, single-impl interfaces without multiple drivers. |
| **Pure UI** | Keep presentation components free of business state mutation. | God views making direct API / DB queries. |
| **Boundary Mocks**| Mock only system boundaries (I/O, network, clocks). | Mocking domain models or internal algorithms. |
