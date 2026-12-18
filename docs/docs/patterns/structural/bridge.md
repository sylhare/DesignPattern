---
id: bridge
title: Bridge Pattern
sidebar_label: Bridge
description: Structural pattern decoupling an abstraction from its implementation so that the two can vary independently.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Bridge Pattern

The **Bridge Pattern** is a structural design pattern that divides a large class or a set of closely related classes into two separate hierarchies (**Abstraction** and **Implementation**) that can be developed independently.

---

## Problem Solved & Intent

### Real-World Analogy

A universal remote control and a television vary independently: you can buy a basic or voice-enabled remote, and pair either one with a Sony TV or a Samsung soundbar. Because the remote delegates low-level actions through a shared device protocol, manufacturers do not have to build a separate remote for every brand and feature combination.

Inheritance cartesian explosion occurs when a class hierarchy branches in two orthogonal dimensions (e.g. `Shape` having variants `Circle` and `Square`, while also needing platform renderers `VectorRenderer` and `RasterRenderer`). Creating subclasses like `VectorCircle`, `RasterCircle`, `VectorSquare`, and `RasterSquare` scales multiplicatively (`N * M`).

The Bridge pattern solves this by:
- Replacing class inheritance with object composition.
- Extracting the implementation dimension into a separate interface hierarchy.
- Holding a reference to the implementation inside the abstraction.

---

## Structural Diagram

```mermaid
classDiagram
    class Shape {
        <<abstract>>
        #renderer: Renderer
        +draw()* string
    }

    class Circle {
        -radius: float
        +draw() string
    }

    class Square {
        -side: float
        +draw() string
    }

    class Renderer {
        <<interface>>
        +renderCircle(radius: float) string
        +renderSquare(side: float) string
    }

    class VectorRenderer {
        +renderCircle(radius: float) string
        +renderSquare(side: float) string
    }

    class RasterRenderer {
        +renderCircle(radius: float) string
        +renderSquare(side: float) string
    }

    Shape <|-- Circle
    Shape <|-- Square
    Shape o--> Renderer : bridge
    Renderer <|.. VectorRenderer
    Renderer <|.. RasterRenderer
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to divide and organize a monolithic class that has several variants of some functionality (such as working with multiple database servers or UI toolkits).
- When you need to switch implementations dynamically at runtime.
- When you want to avoid a compile-time binding between an abstraction and its implementation.

### When NOT to Use
- When your classes only vary along a single dimension.
- In small projects where simple polymorphism or function arguments provide enough flexibility.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Renderer { renderCircle(radius: number): string; }

export abstract class Shape {
  constructor(protected renderer: Renderer) {}
  abstract draw(): string;
}

export class Circle extends Shape {
  constructor(renderer: Renderer, private radius: number) { super(renderer); }
  draw(): string { return this.renderer.renderCircle(this.radius); }
}
// ... VectorRenderer, RasterRenderer, and Square implementations
```

</TabItem>
<TabItem value="go" label="Go">

```go
type Renderer interface { RenderCircle(radius float64) string }

type Circle struct {
	renderer Renderer
	radius   float64
}

func (c *Circle) Draw() string { return c.renderer.RenderCircle(c.radius) }
// ... VectorRenderer, RasterRenderer, and Square types
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class Renderer(ABC):
    @abstractmethod
    def render_circle(self, radius: float) -> str: ...

class Shape(ABC):
    def __init__(self, renderer: Renderer) -> None:
        self._renderer = renderer
    @abstractmethod
    def draw(self) -> str: ...

class Circle(Shape):
    def __init__(self, renderer: Renderer, radius: float) -> None:
        super().__init__(renderer)
        self.radius = radius
    def draw(self) -> str: return self._renderer.render_circle(self.radius)
# ... VectorRenderer, RasterRenderer, and Square classes
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait Renderer { fn render_circle(&self, radius: f64) -> String; }

pub struct Circle<R: Renderer> {
    renderer: R,
    radius: f64,
}

impl<R: Renderer> Circle<R> {
    pub fn draw(&self) -> String { self.renderer.render_circle(self.radius) }
}
// ... VectorRenderer, RasterRenderer, and Square structs
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface Renderer { String renderCircle(double radius); }

public abstract class Shape {
    protected final Renderer renderer;
    public Shape(Renderer renderer) { this.renderer = renderer; }
    public abstract String draw();
}

public class Circle extends Shape {
    private final double radius;
    public Circle(Renderer renderer, double radius) { super(renderer); this.radius = radius; }
    public String draw() { return renderer.renderCircle(radius); }
}
// ... VectorRenderer, RasterRenderer, and Square classes
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Renderer { fun renderCircle(radius: Double): String }

abstract class Shape(protected val renderer: Renderer) {
    abstract fun draw(): String
}

class Circle(renderer: Renderer, private val radius: Double) : Shape(renderer) {
    override fun draw() = renderer.renderCircle(radius)
}
// ... VectorRenderer, RasterRenderer, and Square implementations
```

</TabItem>
</Tabs>

### Full Runnable Code

- **Java**: [`CircleAPI.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/bridge/CircleAPI.java), [`Ball.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/bridge/Ball.java), [`Bubble.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/bridge/Bubble.java), [`BridgeDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/bridge/BridgeDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Bridge](https://refactoring.guru/design-patterns/bridge)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 151-161.
- [Java SE API: `java.sql.Driver`](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/java/sql/Driver.html) (JDBC decouples the SQL abstraction from vendor drivers)
