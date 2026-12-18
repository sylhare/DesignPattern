---
id: code-reduction-yagni
title: Code Reduction & YAGNI
sidebar_label: Code Reduction & YAGNI
description: Software design techniques for eliminating defensive bloat, early returns, parameter objects, and replacing conditionals with polymorphism.
---

# Code Reduction & YAGNI

**YAGNI** (*You Aren't Gonna Need It*) and **Code Reduction** focus on building only what is required today while
keeping code readable and easy to change.

```mermaid
flowchart LR
    A[Bloat & Speculation] -->|YAGNI| B[Essential Domain Logic]
    C[Deep Nested Conditionals] -->|Early Returns| D[Flat Linear Flow]
    E[Monster Argument Lists] -->|Parameter Objects| F[Cohesive Typed Models]
    G[Branching Type Checks] -->|Polymorphism| H[Extensible Strategies]
```


## 1. Early Returns & Guard Clauses

Nested `if-else` ladders increase nesting depth ("arrow anti-pattern").
Flatten execution flow by validating preconditions first and returning early.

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


## 2. Replacing Conditionals with Polymorphism

When branching logic repeatedly switches on a type or rail across multiple functions,
move each branch into a small policy object or function table.
For a full multi-language catalog example using shipping cost calculation,
see the [Strategy Pattern](../patterns/behavioral/strategy.md) guide
([TypeScript][1], [Go][2], [Python][3]).

### Before: Branching Smell
```python
def calculate_processing_fee(rail: str, amount: float) -> float:
    if rail == "CARD":
        return amount * 0.029 + 0.30
    elif rail == "ACH":
        return min(amount * 0.008, 5.0)
    elif rail == "WIRE":
        return 25.0
    raise ValueError(f"Unknown payment rail: {rail}")
```

### After: Polymorphic Dispatch (or Callable Table)
```python
from typing import Callable

FeePolicy = Callable[[float], float]

FEE_POLICIES: dict[str, FeePolicy] = {
    "CARD": lambda amount: amount * 0.029 + 0.30,
    "ACH": lambda amount: min(amount * 0.008, 5.0),
    "WIRE": lambda _amount: 25.0,
}

def calculate_processing_fee(rail: str, amount: float) -> float:
    policy = FEE_POLICIES.get(rail)
    if policy is None:
        raise ValueError(f"Unknown payment rail: {rail}")
    return policy(amount)
```

> **YAGNI Check:** Start with a lookup map of functions when variants are stateless; promote to full Strategy classes only when variants carry state or multiple collaborating methods.


## 3. Parameter Objects

Functions taking 4+ primitive parameters often hide a missing domain concept.
Group cohesive parameters into immutable structures (see also
[OrderBuilder][4] and [FulfillmentOptions][5]).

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


## 4. Result Types vs. Exception Abuse

Reserve exceptions for unexpected failures; return `Result<T, E>` or idiomatic `(value,
error)` tuples for routine business outcomes such as "user not found" or validation errors.
See how Rust models fallible transitions in
[`models.rs`][6].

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


## 5. Lean Software Invariants

| Principle          | Practice                                                      | Anti-Pattern to Eliminate                                        |
| :----------------- | :------------------------------------------------------------ | :--------------------------------------------------------------- |
| **YAGNI**          | Implement features only when required by current specs.       | Premature extension hooks, speculative generic layers.           |
| **KISS**           | Prefer the simplest solution that fulfills all test cases.    | Wrapper sprawl, single-impl interfaces without multiple drivers. |
| **Pure UI**        | Keep presentation components free of business state mutation. | God views making direct API / DB queries.                        |
| **Boundary Mocks** | Mock only system boundaries (I/O, network, clocks).           | Mocking domain models or internal algorithms.                    |


## Further Reading & References

- [Martin Fowler: Yagni][7]
- Martin Fowler, *Refactoring: Improving the Design of Existing Code* (2nd ed., Addison-Wesley, 2018)
- [Refactoring.Guru: Replace Nested Conditional with Guard Clauses][8]
- [Refactoring.Guru: Introduce Parameter Object][9]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/behavioral/strategy.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/behavioral/strategy.go
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/behavioral/strategy.py
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/builder.go
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/synergies/order_fulfillment/facade.go
[6]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/synergies/order_fulfillment/models.rs
[7]: https://martinfowler.com/bliki/Yagni.html
[8]: https://refactoring.guru/replace-nested-conditional-with-guard-clauses
[9]: https://refactoring.guru/introduce-parameter-object
