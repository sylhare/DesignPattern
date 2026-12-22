---
id: code-reduction-yagni
title: Code Reduction & YAGNI
sidebar_label: Code Reduction & YAGNI
description: Software design techniques for eliminating defensive bloat, early returns, parameter objects, and replacing conditionals with polymorphism.
---

# Code Reduction & YAGNI

**YAGNI** (*You Aren't Gonna Need It*) and **Code Reduction** focus on building only what is required today while
keeping code readable and easy to change.

```escalidraw
{
  "elements": [
    {
      "id": "yagni_before_card_1",
      "type": "rectangle",
      "x": 20,
      "y": 20,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#ffe3e3",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_before_text_1",
      "type": "text",
      "x": 20,
      "y": 32,
      "width": 220,
      "height": 40,
      "text": "Bloat &\nSpeculation",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_arrow_1",
      "type": "arrow",
      "x": 260,
      "y": 57,
      "width": 140,
      "height": 0,
      "points": [[0, 0], [140, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "yagni_label_1",
      "type": "text",
      "x": 245,
      "y": 32,
      "width": 170,
      "height": 20,
      "text": "YAGNI",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_after_card_1",
      "type": "rectangle",
      "x": 420,
      "y": 20,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_after_text_1",
      "type": "text",
      "x": 420,
      "y": 32,
      "width": 220,
      "height": 40,
      "text": "Essential Domain\nLogic",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_before_card_2",
      "type": "rectangle",
      "x": 20,
      "y": 105,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_before_text_2",
      "type": "text",
      "x": 20,
      "y": 117,
      "width": 220,
      "height": 40,
      "text": "Deep Nested\nConditionals",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_arrow_2",
      "type": "arrow",
      "x": 260,
      "y": 142,
      "width": 140,
      "height": 0,
      "points": [[0, 0], [140, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "yagni_label_2",
      "type": "text",
      "x": 245,
      "y": 117,
      "width": 170,
      "height": 20,
      "text": "Early Returns",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_after_card_2",
      "type": "rectangle",
      "x": 420,
      "y": 105,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_after_text_2",
      "type": "text",
      "x": 420,
      "y": 117,
      "width": 220,
      "height": 40,
      "text": "Flat Linear\nFlow",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_before_card_3",
      "type": "rectangle",
      "x": 20,
      "y": 190,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#ffe3e3",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_before_text_3",
      "type": "text",
      "x": 20,
      "y": 202,
      "width": 220,
      "height": 40,
      "text": "Monster Argument\nLists",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_arrow_3",
      "type": "arrow",
      "x": 260,
      "y": 227,
      "width": 140,
      "height": 0,
      "points": [[0, 0], [140, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "yagni_label_3",
      "type": "text",
      "x": 245,
      "y": 202,
      "width": 170,
      "height": 20,
      "text": "Parameter Objects",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_after_card_3",
      "type": "rectangle",
      "x": 420,
      "y": 190,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_after_text_3",
      "type": "text",
      "x": 420,
      "y": 202,
      "width": 220,
      "height": 40,
      "text": "Cohesive Typed\nModels",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_before_card_4",
      "type": "rectangle",
      "x": 20,
      "y": 275,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_before_text_4",
      "type": "text",
      "x": 20,
      "y": 287,
      "width": 220,
      "height": 40,
      "text": "Branching Type\nChecks",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_arrow_4",
      "type": "arrow",
      "x": 260,
      "y": 312,
      "width": 140,
      "height": 0,
      "points": [[0, 0], [140, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "yagni_label_4",
      "type": "text",
      "x": 245,
      "y": 287,
      "width": 170,
      "height": 20,
      "text": "Polymorphism",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "yagni_after_card_4",
      "type": "rectangle",
      "x": 420,
      "y": 275,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "yagni_after_text_4",
      "type": "text",
      "x": 420,
      "y": 287,
      "width": 220,
      "height": 40,
      "text": "Extensible\nStrategies",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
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
