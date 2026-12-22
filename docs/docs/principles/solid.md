---
id: solid
title: SOLID Principles
sidebar_label: SOLID
description: Breakdown of Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion principles.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# SOLID Principles

The **SOLID** principles are five design guidelines formulated by Robert C. Martin (Uncle Bob) to create maintainable,
understandable, and flexible software architectures.

```escalidraw
{
  "elements": [
    {
      "id": "solid_s",
      "type": "rectangle",
      "x": 20,
      "y": 20,
      "width": 140,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "solid_s_text",
      "type": "text",
      "x": 20,
      "y": 35,
      "width": 140,
      "height": 40,
      "text": "S: Single\nResponsibility",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "solid_arr_0",
      "type": "arrow",
      "x": 160,
      "y": 55,
      "width": 35,
      "height": 0,
      "points": [[0, 0], [35, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "solid_o",
      "type": "rectangle",
      "x": 195,
      "y": 20,
      "width": 140,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "solid_o_text",
      "type": "text",
      "x": 195,
      "y": 35,
      "width": 140,
      "height": 40,
      "text": "O: Open /\nClosed",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "solid_arr_1",
      "type": "arrow",
      "x": 335,
      "y": 55,
      "width": 35,
      "height": 0,
      "points": [[0, 0], [35, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "solid_l",
      "type": "rectangle",
      "x": 370,
      "y": 20,
      "width": 140,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "solid_l_text",
      "type": "text",
      "x": 370,
      "y": 35,
      "width": 140,
      "height": 40,
      "text": "L: Liskov\nSubstitution",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "solid_arr_2",
      "type": "arrow",
      "x": 510,
      "y": 55,
      "width": 35,
      "height": 0,
      "points": [[0, 0], [35, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "solid_i",
      "type": "rectangle",
      "x": 545,
      "y": 20,
      "width": 140,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "solid_i_text",
      "type": "text",
      "x": 545,
      "y": 35,
      "width": 140,
      "height": 40,
      "text": "I: Interface\nSegregation",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "solid_arr_3",
      "type": "arrow",
      "x": 685,
      "y": 55,
      "width": 35,
      "height": 0,
      "points": [[0, 0], [35, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "solid_d",
      "type": "rectangle",
      "x": 720,
      "y": 20,
      "width": 140,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#ffe3e3",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "solid_d_text",
      "type": "text",
      "x": 720,
      "y": 35,
      "width": 140,
      "height": 40,
      "text": "D: Dependency\nInversion",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```


## 1. Single Responsibility Principle (SRP)

> *"A class or module should have one, and only one, reason to change."*

### The Anti-Pattern: God Class / Mixed Concerns
A single class responsible for business logic, persistence, and external presentation.

```mermaid
classDiagram
    class UserReport {
        +calculatePayroll()
        +saveToDatabase()
        +renderHtml()
        +sendEmailNotification()
    }
    note for UserReport "Violates SRP: 4 different reasons to change"
```

### Remedy: Separation into Focused Collaborators

Split into distinct, cohesive modules where each collaborator addresses a single actor or responsibility.

```mermaid
classDiagram
    class PayrollCalculator {
        +calculatePayroll(employee)
    }
    class UserRepository {
        +save(user)
    }
    class ReportRenderer {
        +renderHtml(reportData)
    }
    class NotificationService {
        +sendEmail(recipient, payload)
    }
```

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
// Remedy: Focused classes with single responsibilities
export class PayrollCalculator {
  calculate(employee: Employee): Money {
    return employee.baseSalary.add(employee.bonus);
  }
}

export class UserRepository {
  async save(user: User): Promise<void> {
    // Database persistence logic only
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type PayrollCalculator struct{}

func (PayrollCalculator) Calculate(e Employee) Money {
	return e.BaseSalary.Add(e.Bonus)
}

type UserRepository struct{ db *sql.DB }

func (r *UserRepository) Save(ctx context.Context, u User) error {
	// Database persistence logic only
	return nil
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
class PayrollCalculator:
    def calculate(self, employee: Employee) -> Money:
        return employee.base_salary + employee.bonus


class UserRepository:
    def save(self, user: User) -> None:
        # Database persistence logic only
        ...
```

</TabItem>
</Tabs>


## 2. Open/Closed Principle (OCP)

> *"Software entities should be open for extension, but closed for modification."*

### The Anti-Pattern: Fragile Conditionals
Adding a new type requires modifying existing `if-else` or `switch` blocks throughout the codebase.

```typescript
// Anti-pattern: Modifying existing logic whenever a new discount type arrives
function calculateDiscount(type: string, amount: number): number {
  if (type === 'VIP') return amount * 0.2;
  if (type === 'SEASONAL') return amount * 0.15;
  if (type === 'CLEARANCE') return amount * 0.5; // modified existing function!
  return 0;
}
```

### Remedy: Strategy / Polymorphic Abstraction

Define an interface or abstract contract and add new behaviors through new implementations without editing tested code.
See the runnable [Strategy Pattern](../patterns/behavioral/strategy.md) implementations in
[TypeScript][1], [Go][2], and [Python][3].

```mermaid
classDiagram
    class DiscountStrategy {
        <<interface>>
        +apply(amount: number) number
    }
    class VipDiscount {
        +apply(amount: number) number
    }
    class SeasonalDiscount {
        +apply(amount: number) number
    }
    class ClearanceDiscount {
        +apply(amount: number) number
    }

    DiscountStrategy <|.. VipDiscount
    DiscountStrategy <|.. SeasonalDiscount
    DiscountStrategy <|.. ClearanceDiscount
```

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface DiscountStrategy {
  apply(amount: number): number;
}

export class VipDiscount implements DiscountStrategy {
  apply(amount: number): number {
    return amount * 0.80;
  }
}

export class SeasonalDiscount implements DiscountStrategy {
  apply(amount: number): number {
    return amount * 0.85;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type DiscountStrategy interface {
	Apply(amount float64) float64
}

type VipDiscount struct{}

func (VipDiscount) Apply(amount float64) float64 { return amount * 0.80 }

type SeasonalDiscount struct{}

func (SeasonalDiscount) Apply(amount float64) float64 { return amount * 0.85 }
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
from decimal import Decimal

class DiscountStrategy(ABC):
    @abstractmethod
    def apply(self, amount: Decimal) -> Decimal:
        raise NotImplementedError

class VipDiscount(DiscountStrategy):
    def apply(self, amount: Decimal) -> Decimal:
        return amount * Decimal("0.80")

class SeasonalDiscount(DiscountStrategy):
    def apply(self, amount: Decimal) -> Decimal:
        return amount * Decimal("0.85")
```

</TabItem>
</Tabs>


## 3. Liskov Substitution Principle (LSP)

> *"Subtypes must be substitutable for their base types without altering program correctness."*

### The Anti-Pattern: Classic Square-Rectangle Problem

Derived classes override base behavior in ways that break invariants expected by callers.

```mermaid
classDiagram
    class Rectangle {
        +setWidth(w)
        +setHeight(h)
        +getArea()
    }
    class Square {
        +setWidth(w)
        +setHeight(h)
    }
    Rectangle <|-- Square
    note for Square "Square breaks caller expectations when width and height are decoupled"
```

```python
# Anti-pattern: Modifying height unexpectedly changes width
class Rectangle:
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

class Square(Rectangle):
    def set_width(self, w: float):
        self.width = w
        self.height = w  # Unexpected side effect violates LSP
```

### Remedy: Immutable Shapes or Composition

Avoid inheriting mutable behavior if constraints cannot be generalized.
Model distinct contracts or shared query interfaces.

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Shape {
  area(): number;
}

export class Rectangle implements Shape {
  constructor(readonly width: number, readonly height: number) {}
  area(): number {
    return this.width * this.height;
  }
}

export class Square implements Shape {
  constructor(readonly side: number) {}
  area(): number {
    return this.side * this.side;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type Shape interface {
	Area() float64
}

type Rectangle struct {
	Width, Height float64
}

func (r Rectangle) Area() float64 { return r.Width * r.Height }

type Square struct {
	Side float64
}

func (s Square) Area() float64 { return s.Side * s.Side }
```

</TabItem>
<TabItem value="python" label="Python">

```python
from dataclasses import dataclass
from typing import Protocol


class Shape(Protocol):
    def area(self) -> float: ...


@dataclass(frozen=True)
class Rectangle:
    width: float
    height: float

    def area(self) -> float:
        return self.width * self.height


@dataclass(frozen=True)
class Square:
    side: float

    def area(self) -> float:
        return self.side * self.side
```

</TabItem>
</Tabs>


## 4. Interface Segregation Principle (ISP)

> *"Clients should not be forced to depend upon interfaces that they do not use."*

### The Anti-Pattern: Fat Interfaces

Forcing consumers to implement dummy or unsupported methods.

```mermaid
classDiagram
    class Worker {
        <<interface>>
        +work()
        +eat()
        +sleep()
        +chargeBattery()
    }
    class RobotWorker {
        +work()
        +eat() throws UnsupportedException
        +sleep() throws UnsupportedException
        +chargeBattery()
    }
    Worker <|.. RobotWorker
```

### Remedy: Role Interfaces

Decompose fat interfaces into narrow, client-focused interfaces.

```mermaid
classDiagram
    class Workable {
        <<interface>>
        +work()
    }
    class Rechargeable {
        <<interface>>
        +recharge()
    }
    class HumanWorker {
        +work()
    }
    class RobotWorker {
        +work()
        +recharge()
    }

    Workable <|.. HumanWorker
    Workable <|.. RobotWorker
    Rechargeable <|.. RobotWorker
```

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Workable {
  work(): void;
}

export interface Rechargeable {
  recharge(): void;
}

export class RobotWorker implements Workable, Rechargeable {
  work(): void { /* ... */ }
  recharge(): void { /* ... */ }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type Workable interface {
	Work()
}

type Rechargeable interface {
	Recharge()
}

type RobotWorker struct{}

func (RobotWorker) Work()     { /* ... */ }
func (RobotWorker) Recharge() { /* ... */ }
```

</TabItem>
<TabItem value="python" label="Python">

```python
from typing import Protocol


class Workable(Protocol):
    def work(self) -> None: ...


class Rechargeable(Protocol):
    def recharge(self) -> None: ...


class RobotWorker:
    def work(self) -> None: ...
    def recharge(self) -> None: ...
```

</TabItem>
</Tabs>


## 5. Dependency Inversion Principle (DIP)

> *"High-level modules should not depend on low-level modules. Both should depend on abstractions. Abstractions should not depend on details; details should depend on abstractions."*

### The Anti-Pattern: Direct Hardcoded Dependencies

High-level business service directly instantiates concrete drivers (e.g., MySQL, AWS S3).

```escalidraw
{
  "elements": [
    {
      "id": "dip_anti_service",
      "type": "rectangle",
      "x": 20,
      "y": 20,
      "width": 170,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "dip_anti_service_text",
      "type": "text",
      "x": 20,
      "y": 35,
      "width": 170,
      "height": 40,
      "text": "OrderService\n(High-Level)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "dip_anti_arrow",
      "type": "arrow",
      "x": 190,
      "y": 55,
      "width": 130,
      "height": 0,
      "points": [[0, 0], [130, 0]],
      "strokeColor": "#e03131",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "dip_anti_arrow_text",
      "type": "text",
      "x": 190,
      "y": 28,
      "width": 130,
      "height": 20,
      "text": "Direct Coupling",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#e03131"
    },
    {
      "id": "dip_anti_driver",
      "type": "rectangle",
      "x": 320,
      "y": 20,
      "width": 170,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#ffe3e3",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "dip_anti_driver_text",
      "type": "text",
      "x": 320,
      "y": 35,
      "width": 170,
      "height": 40,
      "text": "MySQLDriver\n(Low-Level Concrete)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```

### Remedy: Invert the Dependency Arrow via Port / Interface

The high-level module defines the port (interface). The concrete driver adapts to the port.
See this applied end to end in the [Hexagonal Architecture](../architectures/hexagonal-ports-adapters.md)
implementations
([TypeScript][4], [Go][5], [Java][6]).

```escalidraw
{
  "elements": [
    {
      "id": "dip_rem_service",
      "type": "rectangle",
      "x": 20,
      "y": 20,
      "width": 170,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "dip_rem_service_text",
      "type": "text",
      "x": 20,
      "y": 35,
      "width": 170,
      "height": 40,
      "text": "OrderService\n(High-Level)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "dip_rem_arr1",
      "type": "arrow",
      "x": 190,
      "y": 55,
      "width": 80,
      "height": 0,
      "points": [[0, 0], [80, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "dip_rem_port",
      "type": "rectangle",
      "x": 270,
      "y": 20,
      "width": 180,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "dip_rem_port_text",
      "type": "text",
      "x": 270,
      "y": 35,
      "width": 180,
      "height": 40,
      "text": "«interface»\nOrderRepository",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "dip_rem_arr2",
      "type": "arrow",
      "x": 540,
      "y": 55,
      "width": 90,
      "height": 0,
      "points": [[0, 0], [-90, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "strokeStyle": "dashed",
      "endArrowhead": "arrow"
    },
    {
      "id": "dip_rem_arr2_text",
      "type": "text",
      "x": 450,
      "y": 28,
      "width": 90,
      "height": 20,
      "text": "implements",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "dip_rem_adapter",
      "type": "rectangle",
      "x": 540,
      "y": 20,
      "width": 180,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "dip_rem_adapter_text",
      "type": "text",
      "x": 540,
      "y": 35,
      "width": 180,
      "height": 40,
      "text": "MySQLAdapter\n(Low-Level Concrete)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface OrderRepository {
  save(order: Order): Promise<void>;
}

export class OrderService {
  constructor(private readonly repository: OrderRepository) {}
}

export class PostgresOrderRepository implements OrderRepository {
  async save(order: Order): Promise<void> {
    // Concrete SQL persistence
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type OrderRepository interface {
	Save(ctx context.Context, order Order) error
}

type OrderService struct {
	repo OrderRepository
}

func NewOrderService(repo OrderRepository) *OrderService {
	return &OrderService{repo: repo}
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
// High-level domain service depends on abstract port
public class OrderService {
    private final OrderRepository repository;

    public OrderService(OrderRepository repository) {
        this.repository = Objects.requireNonNull(repository);
    }
}

// Low-level database detail implements the abstraction
public class PostgresOrderRepository implements OrderRepository {
    // Concrete SQL persistence
}
```

</TabItem>
</Tabs>


## Further Reading & References

- Robert C. Martin, *Clean Architecture: A Craftsman's Guide to Software Structure and Design* (Prentice Hall, 2017)
- Robert C. Martin, *Agile Software Development, Principles, Patterns, and Practices* (Pearson, 2002)
- [Martin Fowler, Inversion of Control Containers and the Dependency Injection Pattern][7]
- [Refactoring.Guru, SOLID Design Principles][8]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/behavioral/strategy.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/behavioral/strategy.go
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/behavioral/strategy.py
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/application/register-user.usecase.ts
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/application/transfer_service.go
[6]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/architectures/hexagonal/OrderService.java
[7]: https://martinfowler.com/articles/injection.html
[8]: https://refactoring.guru/design-patterns
