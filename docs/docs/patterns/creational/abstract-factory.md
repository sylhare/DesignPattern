---
id: abstract-factory
title: Abstract Factory Pattern
sidebar_label: Abstract Factory
description: Creational pattern providing an interface for creating families of related or dependent objects without specifying concrete classes.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Abstract Factory Pattern

The **Abstract Factory Pattern** is a creational design pattern that allows clients to produce families of related objects without specifying their concrete classes. It encapsulates a group of individual factories that have a common theme.

---

## Problem Solved & Intent

When software must support multiple variants of product families (such as UI widgets across operating systems, or cloud drivers across AWS and GCP), client code should not be tightly coupled to concrete product classes. Instantiating concrete variants directly throughout the codebase makes switching suites or introducing new platforms painful and error-prone.

The intent of the Abstract Factory is to:
- Provide an interface for creating families of related or dependent objects.
- Enforce consistency among products that are meant to be used together.
- Decouple client business logic from platform-specific or variant-specific instantiation.

---

## Structural Diagram

```mermaid
classDiagram
    class GUIFactory {
        <<interface>>
        +createButton() Button
        +createCheckbox() Checkbox
    }

    class WindowsFactory {
        +createButton() Button
        +createCheckbox() Checkbox
    }

    class MacFactory {
        +createButton() Button
        +createCheckbox() Checkbox
    }

    class Button {
        <<interface>>
        +render() string
    }

    class Checkbox {
        <<interface>>
        +render() string
    }

    class WindowsButton {
        +render() string
    }
    class WindowsCheckbox {
        +render() string
    }
    class MacButton {
        +render() string
    }
    class MacCheckbox {
        +render() string
    }

    GUIFactory <|.. WindowsFactory
    GUIFactory <|.. MacFactory
    Button <|.. WindowsButton
    Button <|.. MacButton
    Checkbox <|.. WindowsCheckbox
    Checkbox <|.. MacCheckbox
    WindowsFactory ..> WindowsButton : creates
    WindowsFactory ..> WindowsCheckbox : creates
    MacFactory ..> MacButton : creates
    MacFactory ..> MacCheckbox : creates
```

---

## When to Use & When NOT to Use

### When to Use
- When your system needs to be independent of how its products are created, composed, and represented.
- When a system should be configured with one of multiple families of products (e.g., Light vs. Dark UI theme, or Postgres vs. DynamoDB database drivers).
- When you want to enforce that products from one family are never mixed with products from another.

### When NOT to Use
- When product families are unlikely to change or expand.
- When you only need to create a single standalone product (use **Factory Method** instead).
- When introducing the extra layers of factories creates premature abstraction and boilerplate.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Button {
  render(): string;
}

export interface Checkbox {
  render(): string;
}

export interface GUIFactory {
  createButton(): Button;
  createCheckbox(): Checkbox;
}

export class DarkButton implements Button {
  render(): string { return '<button class="dark">Submit</button>'; }
}

export class DarkCheckbox implements Checkbox {
  render(): string { return '<input type="checkbox" class="dark"/>'; }
}

export class DarkThemeFactory implements GUIFactory {
  createButton(): Button { return new DarkButton(); }
  createCheckbox(): Checkbox { return new DarkCheckbox(); }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type Button interface {
	Render() string
}

type Checkbox interface {
	Render() string
}

type GUIFactory interface {
	CreateButton() Button
	CreateCheckbox() Checkbox
}

type DarkButton struct{}
func (d DarkButton) Render() string { return "[Dark Button]" }

type DarkCheckbox struct{}
func (d DarkCheckbox) Render() string { return "[Dark Checkbox]" }

type DarkThemeFactory struct{}
func (f DarkThemeFactory) CreateButton() Button { return DarkButton{} }
func (f DarkThemeFactory) CreateCheckbox() Checkbox { return DarkCheckbox{} }
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class Button(ABC):
    @abstractmethod
    def render(self) -> str: pass

class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: pass

class GUIFactory(ABC):
    @abstractmethod
    def create_button(self) -> Button: pass
    @abstractmethod
    def create_checkbox(self) -> Checkbox: pass

class DarkButton(Button):
    def render(self) -> str: return "[Dark Button]"

class DarkCheckbox(Checkbox):
    def render(self) -> str: return "[Dark Checkbox]"

class DarkThemeFactory(GUIFactory):
    def create_button(self) -> Button: return DarkButton()
    def create_checkbox(self) -> Checkbox: return DarkCheckbox()
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait Button {
    fn render(&self) -> String;
}

pub trait Checkbox {
    fn render(&self) -> String;
}

pub trait GUIFactory {
    fn create_button(&self) -> Box<dyn Button>;
    fn create_checkbox(&self) -> Box<dyn Checkbox>;
}

pub struct DarkButton;
impl Button for DarkButton {
    fn render(&self) -> String { "[Dark Button]".to_string() }
}

pub struct DarkCheckbox;
impl Checkbox for DarkCheckbox {
    fn render(&self) -> String { "[Dark Checkbox]".to_string() }
}

pub struct DarkThemeFactory;
impl GUIFactory for DarkThemeFactory {
    fn create_button(&self) -> Box<dyn Button> { Box::new(DarkButton) }
    fn create_checkbox(&self) -> Box<dyn Checkbox> { Box::new(DarkCheckbox) }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface Button {
    String render();
}

public interface Checkbox {
    String render();
}

public interface GUIFactory {
    Button createButton();
    Checkbox createCheckbox();
}

public class DarkThemeFactory implements GUIFactory {
    public Button createButton() { return () -> "<button class='dark'>OK</button>"; }
    public Checkbox createCheckbox() { return () -> "<input type='checkbox' class='dark'/>"; }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Button { fun render(): String }
interface Checkbox { fun render(): String }

interface GUIFactory {
    fun createButton(): Button
    fun createCheckbox(): Checkbox
}

class DarkThemeFactory : GUIFactory {
    override fun createButton() = object : Button {
        override fun render() = "[Dark Button]"
    }
    override fun createCheckbox() = object : Checkbox {
        override fun render() = "[Dark Checkbox]"
    }
}
```

</TabItem>
</Tabs>
