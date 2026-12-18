---
id: decorator
title: Decorator Pattern
sidebar_label: Decorator
description: Structural pattern attaching additional responsibilities to an object dynamically.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Decorator Pattern

The **Decorator Pattern** (also known as *Wrapper*) is a structural design pattern that lets you attach new behaviors to objects dynamically by placing them inside special wrapper objects that contain the behaviors.

---

## Problem Solved & Intent

### Real-World Analogy

Dressing for winter weather works like the decorator pattern: you put on a base shirt, layer a sweater over it for warmth, and add a raincoat on top for waterproofing. Each layer wraps the previous one and adds a capability without changing the person underneath.

Extending functionality via subclassing produces static inheritance trees that cannot be changed at runtime. When features can be combined in arbitrary ways (e.g., logging, encryption, compression, authentication, caching), creating subclasses for every combination causes class explosion.

The Decorator pattern solves this by:
- Wrapping the target object with another object implementing the same interface.
- Passing requests down the chain while adding custom behaviors before or after delegation.
- Permitting dynamic, runtime composition of multiple decorators in arbitrary orders.

---

## Structural Diagram

```mermaid
classDiagram
    class MessageSender {
        <<interface>>
        +send(message: string) string
    }

    class BaseMessageSender {
        +send(message: string) string
    }

    class MessageSenderDecorator {
        <<abstract>>
        #wrappee: MessageSender
        +send(message: string) string
    }

    class TimestampDecorator {
        +send(message: string) string
    }

    class EncryptionDecorator {
        +send(message: string) string
    }

    MessageSender <|.. BaseMessageSender
    MessageSender <|.. MessageSenderDecorator
    MessageSenderDecorator <|-- TimestampDecorator
    MessageSenderDecorator <|-- EncryptionDecorator
    MessageSenderDecorator o--> MessageSender : wraps
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to assign extra behaviors to objects at runtime without breaking the code that uses these objects.
- When it is awkward or impossible to extend an object’s logic using inheritance (e.g. final classes).
- When layering middleware or filter chains around service execution.

### When NOT to Use
- When the order of decorators is difficult to manage or prone to subtle sequencing bugs.
- When clients rely heavily on concrete component identities rather than the abstract interface.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface MessageSender { send(message: string): string; }

export abstract class MessageSenderDecorator implements MessageSender {
  constructor(protected readonly wrappee: MessageSender) {}
  abstract send(message: string): string;
}

export class TimestampDecorator extends MessageSenderDecorator {
  send(message: string): string {
    return `[2026-01-01T00:00:00Z] ${this.wrappee.send(message)}`;
  }
}
// ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
<TabItem value="go" label="Go">

```go
type MessageSender interface { Send(message string) string }

type TimestampDecorator struct { wrappee MessageSender }

func (t *TimestampDecorator) Send(message string) string {
	return fmt.Sprintf("[2026-01-01T00:00:00Z] %s", t.wrappee.Send(message))
}
// ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class MessageSender(ABC):
    @abstractmethod
    def send(self, message: str) -> str: ...

class TimestampDecorator(MessageSender):
    def __init__(self, wrappee: MessageSender) -> None:
        self._wrappee = wrappee

    def send(self, message: str) -> str:
        return f"[2026-01-01T00:00:00Z] {self._wrappee.send(message)}"
# ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait MessageSender { fn send(&self, message: &str) -> String; }

pub struct TimestampDecorator<T: MessageSender> { inner: T }

impl<T: MessageSender> MessageSender for TimestampDecorator<T> {
    fn send(&self, message: &str) -> String {
        format!("[2026-01-01T00:00:00Z] {}", self.inner.send(message))
    }
}
// ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface MessageSender { String send(String message); }

public class TimestampDecorator implements MessageSender {
    private final MessageSender wrappee;
    public TimestampDecorator(MessageSender wrappee) { this.wrappee = wrappee; }

    public String send(String msg) {
        return "[2026-01-01T00:00:00Z] " + wrappee.send(msg);
    }
}
// ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface MessageSender { fun send(message: String): String }

class TimestampDecorator(
    private val wrappee: MessageSender,
) : MessageSender by wrappee {
    override fun send(message: String) =
        "[2026-01-01T00:00:00Z] ${wrappee.send(message)}"
}
// ... BaseMessageSender and EncryptionDecorator
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/structural/decorator.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/structural/decorator.ts)
- **Go**: [`go/pkg/patterns/structural/decorator.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/structural/decorator.go)
- **Python**: [`python/src/design_patterns/patterns/structural/decorator.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/structural/decorator.py)
- **Rust**: [`rust/src/patterns/structural/decorator.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/structural/decorator.rs)
- **Java**: [`DrawDecorator.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/decorator/DrawDecorator.java), [`PricingDecorator.java`](https://github.com/sylhare/DesignPattern/blob/master/java/src/main/java/com/designpattern/synergies/order_fulfillment/PricingDecorator.java)
- **Kotlin**: [`Delegation.kt`](https://github.com/sylhare/DesignPattern/blob/master/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/Delegation.kt)

---

## Further Reading & References

- [Refactoring.Guru: Decorator](https://refactoring.guru/design-patterns/decorator)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 175-184.
- [Java SE API: `BufferedInputStream`](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/io/BufferedInputStream.html) (classic `java.io` decorator)
- [Kotlin Documentation: Delegation (`by`)](https://kotlinlang.org/docs/delegation.html)
