---
id: mediator
title: Mediator Pattern
sidebar_label: Mediator
description: Behavioral pattern reducing chaotic dependencies between objects by restricting direct communication and forcing them to collaborate solely through a mediator.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Mediator Pattern

The **Mediator Pattern** is a behavioral design pattern that reduces chaotic dependencies between objects. The pattern restricts direct communications between the objects and forces them to collaborate only via a mediator object.

---

## Problem Solved & Intent

### Real-World Analogy

Think of an airport air traffic control tower. Pilots do not radio every other plane in the sky to negotiate who lands first; instead, every pilot talks solely to the tower, which coordinates takeoffs and landings safely.

In rich GUI dialogue boxes, microservice coordinators, or chat systems, individual components (text fields, checkboxes, buttons) often need to react to one another's state. When every component holds references to all other components, a complex "many-to-many" spaghetti network forms. Modifying or reusing a single component becomes very difficult.

The Mediator pattern solves this by:
- Replacing `M:N` tangled relationships with `1:N` relationships centered around a mediator.
- Encapsulating interaction rules and state orchestration in the mediator.
- Allowing individual colleague components to remain completely decoupled from one another.

---

## Structural Diagram

```mermaid
classDiagram
    class ChatMediator {
        <<interface>>
        +sendMessage(msg: string, user: User)
        +addUser(user: User)
    }

    class ChatRoom {
        -users: User[]
        +sendMessage(msg: string, user: User)
        +addUser(user: User)
    }

    class User {
        #mediator: ChatMediator
        #name: string
        +send(msg: string)
        +receive(msg: string) string
    }

    ChatMediator <|.. ChatRoom
    ChatRoom o--> User : coordinates
    User o--> ChatMediator : communicates via
```

---

## When to Use & When NOT to Use

### When to Use
- When it’s hard to change some of the classes because they are tightly coupled to dozens of other classes.
- When you can’t reuse a component in a different program because it’s too dependent on other components.
- When you find yourself creating tons of component subclasses just to reuse basic behavior in different contexts.

### When NOT to Use
- When the mediator grows over time into an unmaintainable "God Object" with too many responsibilities.
- When the number of communicating parties is small (2–3) and direct references are clearer.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface ChatMediator {
  sendMessage(message: string, sender: User): void;
  addUser(user: User): void;
}

export abstract class User {
  constructor(protected mediator: ChatMediator, public name: string) {}
  abstract send(message: string): void;
  abstract receive(message: string): string;
}

export class ChatRoom implements ChatMediator {
  private users: User[] = [];

  addUser(user: User): void { this.users.push(user); }

  sendMessage(message: string, sender: User): void {
    for (const u of this.users) {
      if (u !== sender) {
        u.receive(`[${sender.name}]: ${message}`);
      }
    }
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "fmt"

type Mediator interface {
	SendMessage(msg string, sender string) []string
	AddUser(name string)
}

type ChatRoom struct {
	users []string
}

func (c *ChatRoom) AddUser(name string) {
	c.users = append(c.users, name)
}

func (c *ChatRoom) SendMessage(msg string, sender string) []string {
	var deliveries []string
	for _, u := range c.users {
		if u != sender {
			deliveries = append(deliveries, fmt.Sprintf("%s received: [%s] %s", u, sender, msg))
		}
	}
	return deliveries
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
from typing import List

class ChatMediator(ABC):
    @abstractmethod
    def send_message(self, message: str, sender: "User") -> None: pass

class User(ABC):
    def __init__(self, mediator: ChatMediator, name: str) -> None:
        self.mediator = mediator
        self.name = name

    def send(self, message: str) -> None:
        self.mediator.send_message(message, self)

    @abstractmethod
    def receive(self, message: str) -> str: pass

class ChatRoom(ChatMediator):
    def __init__(self) -> None:
        self._users: List[User] = []

    def add_user(self, user: User) -> None:
        self._users.append(user)

    def send_message(self, message: str, sender: User) -> None:
        for u in self._users:
            if u is not sender:
                u.receive(f"[{sender.name}]: {message}")
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct ChatRoom {
    users: Vec<String>,
}

impl ChatRoom {
    pub fn new() -> Self { Self { users: Vec::new() } }
    pub fn add_user(&mut self, user: impl Into<String>) { self.users.push(user.into()); }

    pub fn broadcast(&self, sender: &str, msg: &str) -> Vec<String> {
        self.users.iter()
            .filter(|&u| u != sender)
            .map(|u| format!("{u} received from {sender}: {msg}"))
            .collect()
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/mediator/MediatorDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/mediator/MediatorDemo.java)

```java
import java.util.ArrayList;
import java.util.List;

public class ChatRoom {
    private final List<String> users = new ArrayList<>();

    public void addUser(String user) { users.add(user); }

    public void broadcast(String sender, String message) {
        for (String user : users) {
            if (!user.equals(sender)) {
                System.out.println(user + " received [" + sender + "]: " + message);
            }
        }
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
class ChatRoom {
    private val users = mutableListOf<String>()

    fun addUser(user: String) = users.add(user)

    fun broadcast(sender: String, message: String): List<String> =
        users.filter { it != sender }.map { "$it received [$sender]: $message" }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Mediator](https://refactoring.guru/design-patterns/mediator).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Mediator, p. 273).
