---
id: observer
title: Observer Pattern
sidebar_label: Observer
description: Behavioral pattern defining a one-to-many dependency between objects so that when one object changes state, all its dependents are notified automatically.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Observer Pattern

The **Observer Pattern** is a behavioral design pattern that defines a subscription mechanism to notify multiple objects about any events that happen to the object they’re observing.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a magazine subscription. Readers do not call the printing press every morning asking if a new issue is out; instead, they subscribe once, and the publisher automatically mails every new issue to everyone on the list until a reader cancels.

In decoupled architectures, an object (Subject/Publisher) often undergoes state changes that multiple downstream systems (Observers/Subscribers) need to know about (e.g. updating UI views, invalidating caches, sending audit alerts, reserving inventory). If the subject directly holds references to all these diverse services and invokes them synchronously, it becomes tightly coupled to side-effect concerns.

The Observer pattern solves this by:
- Creating a clean one-to-many dependency model.
- Providing a standard subscription interface (`subscribe`, `unsubscribe`, `notify`).
- Decoupling the publisher from the number, type, and implementation of listeners.

---

## Structural Diagram

```mermaid
classDiagram
    class Observable~T~ {
        -observers: Observer~T~[]
        +subscribe(o: Observer~T~)
        +unsubscribe(o: Observer~T~)
        +notify(data: T)
    }

    class Observer~T~ {
        <<interface>>
        +update(data: T)
    }

    class InventoryObserver {
        +update(data: T)
    }

    class EmailNotificationObserver {
        +update(data: T)
    }

    Observer <|.. InventoryObserver
    Observer <|.. EmailNotificationObserver
    Observable o--> Observer : notifies
```

---

## When to Use & When NOT to Use

### When to Use
- When changes to the state of one object require changing other objects, and the set of objects is unknown beforehand or dynamic.
- When an object must notify other objects without making assumptions about who or what those objects are.
- In event-driven UI frameworks and reactive message dispatchers.

### When NOT to Use
- When listeners must execute in a strict deterministic order with transactional rollback (use **Chain of Responsibility** or **Command**).
- When subscriber leaks occur due to forgetting to unsubscribe (dangling references in garbage-collected languages).

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`typescript/src/patterns/behavioral/observer.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/behavioral/observer.ts)

```typescript
export interface Observer<T> {
  update(data: T): void;
}

export class Observable<T> {
  private observers: Set<Observer<T>> = new Set();

  subscribe(observer: Observer<T>): void {
    this.observers.add(observer);
  }

  unsubscribe(observer: Observer<T>): void {
    this.observers.delete(observer);
  }

  notify(data: T): void {
    for (const observer of this.observers) {
      observer.update(data);
    }
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`go/pkg/patterns/behavioral/observer.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/behavioral/observer.go)

```go
package patterns

import "sync"

type Observer interface {
	Update(data string)
}

type Observable struct {
	mu        sync.RWMutex
	observers map[Observer]struct{}
}

func NewObservable() *Observable {
	return &Observable{observers: make(map[Observer]struct{})}
}

func (o *Observable) Subscribe(obs Observer) {
	o.mu.Lock(); defer o.mu.Unlock()
	o.observers[obs] = struct{}{}
}

func (o *Observable) Unsubscribe(obs Observer) {
	o.mu.Lock(); defer o.mu.Unlock()
	delete(o.observers, obs)
}

func (o *Observable) Notify(data string) {
	o.mu.RLock(); defer o.mu.RUnlock()
	for obs := range o.observers { obs.Update(data) }
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`python/src/design_patterns/patterns/behavioral/observer.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/behavioral/observer.py)

```python
from abc import ABC, abstractmethod
from typing import Generic, Set, TypeVar

T = TypeVar("T")

class Observer(ABC, Generic[T]):
    @abstractmethod
    def update(self, data: T) -> None: pass

class Observable(Generic[T]):
    def __init__(self) -> None:
        self._observers: Set[Observer[T]] = set()

    def subscribe(self, observer: Observer[T]) -> None:
        self._observers.add(observer)

    def unsubscribe(self, observer: Observer[T]) -> None:
        self._observers.discard(observer)

    def notify(self, data: T) -> None:
        for obs in list(self._observers):
            obs.update(data)
```

</TabItem>
<TabItem value="rust" label="Rust">

> Source: [`rust/src/patterns/behavioral/observer.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/behavioral/observer.rs)

```rust
use std::sync::{Arc, Mutex};

pub trait Observer: Send + Sync {
    fn update(&self, message: &str);
}

pub struct Observable {
    observers: Mutex<Vec<Arc<dyn Observer>>>,
}

impl Observable {
    pub fn new() -> Self {
        Self { observers: Mutex::new(Vec::new()) }
    }

    pub fn subscribe(&self, observer: Arc<dyn Observer>) {
        self.observers.lock().unwrap().push(observer);
    }

    pub fn notify(&self, message: &str) {
        let list = self.observers.lock().unwrap();
        for obs in list.iter() {
            obs.update(message);
        }
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/observer/ObserverDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/observer/ObserverDemo.java)

```java
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

public interface Observer<T> {
    void update(T event);
}

public class Observable<T> {
    private final List<Observer<T>> observers = new CopyOnWriteArrayList<>();

    public void subscribe(Observer<T> o) { observers.add(o); }
    public void unsubscribe(Observer<T> o) { observers.remove(o); }
    public void notify(T event) {
        for (Observer<T> o : observers) o.update(event);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Observer<T> {
    fun update(event: T)
}

class Observable<T> {
    private val observers = mutableListOf<Observer<T>>()

    fun subscribe(o: Observer<T>) = observers.add(o)
    fun unsubscribe(o: Observer<T>) = observers.remove(o)
    fun notify(event: T) = observers.forEach { it.update(event) }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Observer](https://refactoring.guru/design-patterns/observer).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Observer, p. 293).
