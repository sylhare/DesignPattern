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
export interface MessageSender {
  send(message: string): string;
}

export class BaseMessageSender implements MessageSender {
  send(message: string): string { return message; }
}

export abstract class MessageSenderDecorator implements MessageSender {
  constructor(protected readonly wrappee: MessageSender) {}
  abstract send(message: string): string;
}

export class TimestampDecorator extends MessageSenderDecorator {
  send(message: string): string {
    return `[2026-01-01T00:00:00Z] ${this.wrappee.send(message)}`;
  }
}

export class EncryptionDecorator extends MessageSenderDecorator {
  send(message: string): string {
    const raw = this.wrappee.send(message);
    return `ENCRYPTED:${Buffer.from(raw).toString('base64')}`;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import (
	"encoding/base64"
	"fmt"
)

type MessageSender interface {
	Send(message string) string
}

type BaseMessageSender struct{}
func (b *BaseMessageSender) Send(message string) string { return message }

type TimestampDecorator struct {
	wrappee MessageSender
}
func (t *TimestampDecorator) Send(message string) string {
	return fmt.Sprintf("[2026-01-01T00:00:00Z] %s", t.wrappee.Send(message))
}

type EncryptionDecorator struct {
	wrappee MessageSender
}
func (e *EncryptionDecorator) Send(message string) string {
	encoded := base64.StdEncoding.EncodeToString([]byte(e.wrappee.Send(message)))
	return fmt.Sprintf("ENCRYPTED:%s", encoded)
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import base64
from abc import ABC, abstractmethod

class MessageSender(ABC):
    @abstractmethod
    def send(self, message: str) -> str: pass

class BaseMessageSender(MessageSender):
    def send(self, message: str) -> str: return message

class MessageSenderDecorator(MessageSender, ABC):
    def __init__(self, wrappee: MessageSender) -> None:
        self._wrappee = wrappee

class TimestampDecorator(MessageSenderDecorator):
    def send(self, message: str) -> str:
        return f"[2026-01-01T00:00:00Z] {self._wrappee.send(message)}"

class EncryptionDecorator(MessageSenderDecorator):
    def send(self, message: str) -> str:
        raw = self._wrappee.send(message)
        encoded = base64.b64encode(raw.encode()).decode()
        return f"ENCRYPTED:{encoded}"
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait MessageSender {
    fn send(&self, message: &str) -> String;
}

pub struct BaseMessageSender;
impl MessageSender for BaseMessageSender {
    fn send(&self, message: &str) -> String { message.to_string() }
}

pub struct TimestampDecorator<T: MessageSender> {
    inner: T,
}
impl<T: MessageSender> MessageSender for TimestampDecorator<T> {
    fn send(&self, message: &str) -> String {
        format!("[2026-01-01T00:00:00Z] {}", self.inner.send(message))
    }
}

pub struct EncryptionDecorator<T: MessageSender> {
    inner: T,
}
impl<T: MessageSender> MessageSender for EncryptionDecorator<T> {
    fn send(&self, message: &str) -> String {
        format!("ENCRYPTED:[{}]", self.inner.send(message))
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.Base64;

public interface MessageSender {
    String send(String message);
}

public class BaseMessageSender implements MessageSender {
    public String send(String message) { return message; }
}

public class TimestampDecorator implements MessageSender {
    private final MessageSender wrappee;
    public TimestampDecorator(MessageSender wrappee) { this.wrappee = wrappee; }
    public String send(String msg) {
        return "[2026-01-01T00:00:00Z] " + wrappee.send(msg);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface MessageSender {
    fun send(message: String): String
}

class BaseMessageSender : MessageSender {
    override fun send(message: String) = message
}

// Kotlin interface delegation allows clean decorator syntax
class TimestampDecorator(
    private val wrappee: MessageSender
) : MessageSender by wrappee {
    override fun send(message: String) =
        "[2026-01-01T00:00:00Z] ${wrappee.send(message)}"
}
```

</TabItem>
</Tabs>
