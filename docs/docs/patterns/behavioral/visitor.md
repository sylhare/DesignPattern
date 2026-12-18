---
id: visitor
title: Visitor Pattern
sidebar_label: Visitor
description: Behavioral pattern separating algorithms from the objects on which they operate.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Visitor Pattern

The **Visitor Pattern** is a behavioral design pattern that allows adding new operations to existing object structures without modifying those structures.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a building inspector visiting a neighborhood of homes, schools, and factories. Rather than training each building's owner to run fire-safety, plumbing, and electrical audits, specialized inspectors visit each building and apply the rules tailored to that building type.

Consider a document object model or AST with diverse nodes (e.g., `Paragraph`, `Table`, `Image`). If you need to add export functions (e.g. Export to HTML, Export to Markdown, Export to PDF), modifying every node class to add export methods pollutes the core data models with presentation and export logic.

The Visitor pattern solves this by:
- Moving operational algorithms into a separate `Visitor` hierarchy.
- Adding a single `accept(visitor: Visitor)` method to the element classes.
- Using double-dispatch (`element.accept(visitor)` calls `visitor.visitElement(this)`), allowing the right method to execute based on both the element type and visitor type.

---

## Structural Diagram

```mermaid
classDiagram
    class ShapeVisitor {
        <<interface>>
        +visitCircle(c: Circle) string
        +visitRectangle(r: Rectangle) string
    }

    class Shape {
        <<interface>>
        +accept(visitor: ShapeVisitor) string
    }

    class Circle {
        +radius: float
        +accept(visitor: ShapeVisitor) string
    }

    class Rectangle {
        +width: float
        +height: float
        +accept(visitor: ShapeVisitor) string
    }

    class AreaCalculatorVisitor {
        +visitCircle(c: Circle) string
        +visitRectangle(r: Rectangle) string
    }

    Shape <|.. Circle
    Shape <|.. Rectangle
    ShapeVisitor <|.. AreaCalculatorVisitor
    Circle ..> ShapeVisitor : double-dispatch
    Rectangle ..> ShapeVisitor : double-dispatch
```

---

## When to Use & When NOT to Use

### When to Use
- When you need to perform an operation across all elements of a complex object tree (such as an AST or scene graph).
- When you want to clean up business logic of auxiliary behaviors from data structures.
- When the object hierarchy rarely changes, but you frequently add new operations over those objects.

### When NOT to Use
- When the element hierarchy changes frequently (adding a new element requires adding a `visit` method to every visitor class).
- When elements do not expose enough public state for visitors to perform their work without breaking encapsulation.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface ShapeVisitor {
  visitCircle(circle: Circle): string;
  visitRectangle(rectangle: Rectangle): string;
}

export interface Shape {
  accept(visitor: ShapeVisitor): string;
}

export class Circle implements Shape {
  constructor(public readonly radius: number) {}
  accept(visitor: ShapeVisitor): string {
    return visitor.visitCircle(this);
  }
}

export class Rectangle implements Shape {
  constructor(public readonly width: number, public readonly height: number) {}
  accept(visitor: ShapeVisitor): string {
    return visitor.visitRectangle(this);
  }
}

export class AreaCalculatorVisitor implements ShapeVisitor {
  visitCircle(circle: Circle): string {
    return `Area: ${(Math.PI * circle.radius * circle.radius).toFixed(2)}`;
  }
  visitRectangle(rectangle: Rectangle): string {
    return `Area: ${(rectangle.width * rectangle.height).toFixed(2)}`;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "fmt"

type ShapeVisitor interface {
	VisitCircle(c *Circle) string
	VisitRectangle(r *Rectangle) string
}

type Shape interface{ Accept(v ShapeVisitor) string }

type Circle struct{ Radius float64 }
func (c *Circle) Accept(v ShapeVisitor) string { return v.VisitCircle(c) }

type Rectangle struct{ Width, Height float64 }
func (r *Rectangle) Accept(v ShapeVisitor) string { return v.VisitRectangle(r) }

type AreaVisitor struct{}
func (a *AreaVisitor) VisitCircle(c *Circle) string {
	return fmt.Sprintf("Circle Area: %.2f", 3.14159*c.Radius*c.Radius)
}
func (a *AreaVisitor) VisitRectangle(r *Rectangle) string {
	return fmt.Sprintf("Rectangle Area: %.2f", r.Width*r.Height)
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
import math

class ShapeVisitor(ABC):
    @abstractmethod
    def visit_circle(self, circle: "Circle") -> str: pass
    @abstractmethod
    def visit_rectangle(self, rectangle: "Rectangle") -> str: pass

class Shape(ABC):
    @abstractmethod
    def accept(self, visitor: ShapeVisitor) -> str: pass

class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def accept(self, visitor: ShapeVisitor) -> str:
        return visitor.visit_circle(self)

class Rectangle(Shape):
    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    def accept(self, visitor: ShapeVisitor) -> str:
        return visitor.visit_rectangle(self)

class AreaVisitor(ShapeVisitor):
    def visit_circle(self, circle: Circle) -> str:
        return f"Area: {math.pi * circle.radius ** 2:.2f}"

    def visit_rectangle(self, rectangle: Rectangle) -> str:
        return f"Area: {rectangle.width * rectangle.height:.2f}"
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub enum Shape {
    Circle { radius: f64 },
    Rectangle { width: f64, height: f64 },
}

// In Rust, pattern matching over enums provides an idiomatic, zero-cost alternative to Visitor
pub fn calculate_area(shape: &Shape) -> f64 {
    match shape {
        Shape::Circle { radius } => std::f64::consts::PI * radius * radius,
        Shape::Rectangle { width, height } => width * height,
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/visitor/VisitorDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/visitor/VisitorDemo.java)

```java
public interface ShapeVisitor {
    String visit(Circle circle);
    String visit(Rectangle rectangle);
}

public interface Shape {
    String accept(ShapeVisitor visitor);
}

public class Circle implements Shape {
    public final double radius;
    public Circle(double radius) { this.radius = radius; }
    public String accept(ShapeVisitor visitor) { return visitor.visit(this); }
}

public class AreaVisitor implements ShapeVisitor {
    public String visit(Circle c) { return "Circle area: " + (Math.PI * c.radius * c.radius); }
    public String visit(Rectangle r) { return "Rectangle area: " + (r.width * r.height); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
sealed interface Shape

data class Circle(val radius: Double) : Shape
data class Rectangle(val width: Double, val height: Double) : Shape

// Kotlin smart casting with exhaustive `when` expressions replaces visitor boilerplate:
fun calculateArea(shape: Shape): Double = when (shape) {
    is Circle -> Math.PI * shape.radius * shape.radius
    is Rectangle -> shape.width * shape.height
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Visitor](https://refactoring.guru/design-patterns/visitor).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Visitor, p. 331).
