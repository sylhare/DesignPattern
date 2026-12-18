---
id: factory-method
title: Factory Method Pattern
sidebar_label: Factory Method
description: Creational pattern defining an interface for creating an object, but letting subclasses decide which class to instantiate.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Factory Method Pattern

The **Factory Method Pattern** is a creational design pattern that provides an interface for creating objects in a superclass, while allowing subclasses to alter the type of objects that will be created.

---

## Problem Solved & Intent

### Real-World Analogy

A logistics company's dispatch desk knows how to schedule a delivery, but delegates picking the actual vehicle to regional branches. The road branch creates a truck, while the maritime branch creates a cargo ship, without changing how dispatch tracks the shipment.

Directly coupling business logic to concrete product instantiations violates the Open/Closed Principle. When a new product variant is needed, developers are forced to edit and retest core domain services.

The Factory Method solves this by:
- Delegating object creation to specialized factory methods.
- Allowing new product types to be introduced without breaking existing client code.
- Providing hooks for subclasses to extend or customize the instantiated products.

---

## Structural Diagram

```mermaid
classDiagram
    class Notification {
        <<interface>>
        +send(message: string) string
    }

    class EmailNotification {
        +send(message: string) string
    }
    class SMSNotification {
        +send(message: string) string
    }

    class NotificationCreator {
        <<abstract>>
        +createNotification()* Notification
        +notify(message: string) string
    }

    class EmailNotificationCreator {
        +createNotification() Notification
    }
    class SMSNotificationCreator {
        +createNotification() Notification
    }

    Notification <|.. EmailNotification
    Notification <|.. SMSNotification
    NotificationCreator <|-- EmailNotificationCreator
    NotificationCreator <|-- SMSNotificationCreator
    EmailNotificationCreator ..> EmailNotification : creates
    SMSNotificationCreator ..> SMSNotification : creates
```

---

## When to Use & When NOT to Use

### When to Use
- When you do not know beforehand the exact types and dependencies of the objects your code should work with.
- When you want to provide users of your library or framework with a way to extend its internal components.
- When you want to save system resources by reusing existing objects instead of rebuilding them each time.

### When NOT to Use
- When product creation is trivial and the set of concrete types is permanent and small.
- When it introduces unnecessary subclass hierarchies for simple constructor calls.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Notification { send(message: string): string; }

export abstract class NotificationCreator {
  abstract createNotification(): Notification;
  notify(message: string): string {
    return this.createNotification().send(message);
  }
}

export class EmailNotificationCreator extends NotificationCreator {
  createNotification(): Notification { return new EmailNotification(); }
}
// ... EmailNotification, SMSNotification, and SMSNotificationCreator
```

</TabItem>
<TabItem value="go" label="Go">

```go
type Notification interface { Send(message string) string }

func CreateNotification(kind string) (Notification, error) {
	switch kind {
	case "email":
		return EmailNotification{}, nil
	// ... additional notification kinds
	default:
		return nil, fmt.Errorf("unknown type: %s", kind)
	}
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class Notification(ABC):
    @abstractmethod
    def send(self, message: str) -> str: ...

class NotificationCreator(ABC):
    @abstractmethod
    def create_notification(self) -> Notification: ...

    def notify(self, message: str) -> str:
        return self.create_notification().send(message)

class EmailNotificationCreator(NotificationCreator):
    def create_notification(self) -> Notification: return EmailNotification()
# ... EmailNotification and SMSNotificationCreator classes
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait Notification { fn send(&self, message: &str) -> String; }

pub enum NotificationType { Email, Sms }

pub struct NotificationFactory;
impl NotificationFactory {
    pub fn create(kind: NotificationType) -> Box<dyn Notification> {
        match kind {
            NotificationType::Email => Box::new(EmailNotification),
            // ... other variants
        }
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface Notification { String send(String message); }

public abstract class NotificationCreator {
    public abstract Notification createNotification();
    public String notify(String msg) { return createNotification().send(msg); }
}

public class EmailNotificationCreator extends NotificationCreator {
    public Notification createNotification() { return new EmailNotification(); }
}
// ... EmailNotification and SMSNotificationCreator
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Notification { fun send(message: String): String }

abstract class NotificationCreator {
    abstract fun createNotification(): Notification
    fun notify(message: String) = createNotification().send(message)
}

class EmailNotificationCreator : NotificationCreator() {
    override fun createNotification() = EmailNotification()
}
// ... EmailNotification and SMSNotificationCreator
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/creational/factory-method.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/creational/factory-method.ts)
- **Go**: [`go/pkg/patterns/creational/factory.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/creational/factory.go)
- **Python**: [`python/src/design_patterns/patterns/creational/factory_method.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/creational/factory_method.py)
- **Rust**: [`rust/src/patterns/creational/factory.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/creational/factory.rs)
- **Java**: [`ShapeFactory.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/factory/ShapeFactory.java), [`FactoryDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/factory/FactoryDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Factory Method](https://refactoring.guru/design-patterns/factory-method)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 107-116.
- Bloch, Joshua (2018), *Effective Java* (3rd ed.), Item 1: "Consider static factory methods instead of constructors".
