---
id: memento
title: Memento Pattern
sidebar_label: Memento
description: Behavioral pattern capturing and externalizing an object's internal state without violating encapsulation, allowing rollback.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Memento Pattern

The **Memento Pattern** is a behavioral design pattern that lets you save and restore the previous state of an object without revealing the details of its implementation or violating encapsulation.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a quick-save slot in a video game. Before entering a boss room, the game packs your health, inventory, and position into an opaque save file; if you lose, the game reloads that save file without ever letting the save-slot menu edit your stats directly.

When creating features like undo/redo, revision history, or checkpointing, an external caretaker needs to save an object's internal state. If the object exposes its private fields to the caretaker via public getters and setters, encapsulation is destroyed.

The Memento pattern solves this by:
- Delegating state serialization to a dedicated `Memento` value object created by the `Originator`.
- Keeping the memento's internal fields inaccessible to the `Caretaker`.
- Allowing the originator to restore its internal fields directly by passing the memento back to `restore(memento)`.

---

## Structural Diagram

```mermaid
classDiagram
    class Editor {
        -content: string
        +createMemento() Memento
        +restore(memento: Memento)
        +type(words: string)
    }

    class Memento {
        -state: string
        +getState() string
    }

    class History {
        -mementos: Memento[]
        +push(m: Memento)
        +pop() Memento
    }

    Editor ..> Memento : creates & restores
    History o--> Memento : stores
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to produce snapshots of the object's state to be able to restore a previous state of the object.
- When direct access to the object's fields/getters/setters would violate its encapsulation.
- For transactional savepoints and rollback mechanics.

### When NOT to Use
- When snapshots are frequent and objects are memory-heavy (can quickly exhaust RAM).
- When the internal state of the originator is simple and public without violating domain invariants.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class Memento {
  constructor(private readonly state: string) {}
  getState(): string { return this.state; }
}

export class Editor {
  private content = '';
  type(words: string): void { this.content += words; }
  getContent(): string { return this.content; }

  createSnapshot(): Memento {
    return new Memento(this.content);
  }

  restore(memento: Memento): void {
    this.content = memento.getState();
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type Memento struct {
	state string
}

func (m *Memento) GetState() string { return m.state }

type Editor struct {
	content string
}

func (e *Editor) Type(words string) { e.content += words }
func (e *Editor) GetContent() string { return e.content }

func (e *Editor) CreateSnapshot() *Memento {
	return &Memento{state: e.content}
}

func (e *Editor) Restore(m *Memento) {
	e.content = m.GetState()
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
class Memento:
    def __init__(self, state: str) -> None:
        self._state = state

    @property
    def state(self) -> str:
        return self._state

class Editor:
    def __init__(self) -> None:
        self._content = ""

    def type_words(self, words: str) -> None:
        self._content += words

    @property
    def content(self) -> str:
        return self._content

    def create_snapshot(self) -> Memento:
        return Memento(self._content)

    def restore(self, memento: Memento) -> None:
        self._content = memento.state
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
#[derive(Clone)]
pub struct Memento {
    state: String,
}

pub struct Editor {
    pub content: String,
}

impl Editor {
    pub fn new() -> Self { Self { content: String::new() } }
    pub fn type_words(&mut self, words: &str) { self.content.push_str(words); }
    pub fn create_snapshot(&self) -> Memento { Memento { state: self.content.clone() } }
    pub fn restore(&mut self, memento: &Memento) { self.content = memento.state.clone(); }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/memento/MementoDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/memento/MementoDemo.java)

```java
public class Editor {
    private String content = "";

    public static record Memento(String state) {}

    public void typeWords(String words) { content += words; }
    public String getContent() { return content; }

    public Memento createSnapshot() { return new Memento(content); }
    public void restore(Memento memento) { this.content = memento.state(); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
class Editor {
    var content: String = ""

    data class Memento(val state: String)

    fun createSnapshot(): Memento = Memento(content)
    fun restore(memento: Memento) { content = memento.state }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Memento](https://refactoring.guru/design-patterns/memento).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Memento, p. 283).
