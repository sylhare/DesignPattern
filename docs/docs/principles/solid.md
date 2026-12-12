---
id: solid
title: SOLID Principles
sidebar_label: SOLID
description: Comprehensive breakdown of Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion principles.
---

# SOLID Principles

The **SOLID** principles are five design guidelines formulated by Robert C. Martin (Uncle Bob) to create maintainable, understandable, and flexible software architectures.

```mermaid
graph TD
    S[S: Single Responsibility] --> O[O: Open / Closed]
    O --> L[L: Liskov Substitution]
    L --> I[I: Interface Segregation]
    I --> D[D: Dependency Inversion]
```

---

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

---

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

---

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

Avoid inheriting mutable behavior if constraints cannot be generalized. Model distinct contracts or shared query interfaces.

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

---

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

---

## 5. Dependency Inversion Principle (DIP)

> *"High-level modules should not depend on low-level modules. Both should depend on abstractions. Abstractions should not depend on details; details should depend on abstractions."*

### The Anti-Pattern: Direct Hardcoded Dependencies

High-level business service directly instantiates concrete drivers (e.g., MySQL, AWS S3).

```mermaid
flowchart LR
    Service[OrderService High-Level] --> MySQL[MySQLDriver Low-Level]
```

### Remedy: Invert the Dependency Arrow via Port / Interface

The high-level module defines the port (interface). The concrete driver adapts to the port.

```mermaid
flowchart LR
    Service[OrderService High-Level] --> Port["<<interface>>\nOrderRepository"]
    MySQL[MySQLAdapter Low-Level] -.->|implements| Port
```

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
