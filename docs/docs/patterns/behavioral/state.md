---
id: state
title: State Pattern
sidebar_label: State
description: Behavioral pattern allowing an object to alter its behavior when its internal state changes, appearing to change its class.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# State Pattern

The **State Pattern** is a behavioral design pattern that allows an object to alter its behavior when its internal
state changes. The object will appear to change its class.


## Problem Solved & Intent

### Real-World Analogy

Think of the buttons on a smartphone. Pressing the side button wakes the screen when the phone is locked,
takes a photo when the camera app is open, or silences an incoming call when the phone is ringing.
The hardware button stays the same, while its behavior depends on the phone's current state.

Finite state machines often suffer from massive conditional branching (nested `switch` or `if/else` statements across
dozens of methods) to check current state flags (`if (state == DRAFT) ... else if (state == PAID) ...`).
Adding new states or altering transition rules requires editing every method,
which is fragile and violates the Open/Closed Principle.

The State pattern solves this by:
- Extracting state-specific behaviors into separate state classes.
- Defining a common state interface (`TrafficLightState`, `OrderState`).
- Delegating state-dependent operations from the context object to the active state object.
- Managing transitions cleanly by having states or the context swap the active state reference.


## Structural Diagram

```mermaid
classDiagram
    class StateContext {
        <<interface>>
        +setState(state: TrafficLightState)
    }

    class TrafficLight {
        -currentState: TrafficLightState
        +change() string
        +getState() TrafficLightState
        +setState(state: TrafficLightState)
    }

    class TrafficLightState {
        <<interface>>
        +name: string
        +next(context: StateContext) string
    }

    class RedState {
        +next(context: StateContext) string
    }

    class GreenState {
        +next(context: StateContext) string
    }

    class YellowState {
        +next(context: StateContext) string
    }

    StateContext <|.. TrafficLight
    TrafficLight o--> TrafficLightState : current state
    TrafficLightState <|.. RedState
    TrafficLightState <|.. GreenState
    TrafficLightState <|.. YellowState
```


## When to Use & When NOT to Use

### When to Use
- When you have an object that behaves differently depending on its current state, the number of states is enormous, and the state-specific code changes frequently.
- When you have a class polluted with massive conditionals that alter how the class's fields behave according to the current values of the class's fields.
- When you want to eliminate duplicate code across similar states and transitions.

### When NOT to Use
- When a state machine has only 2-3 simple states that rarely change (a simple boolean or enum switch is simpler).
- When applying the pattern would over-engineer a simple workflow.


## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`examples/typescript/src/patterns/behavioral/state.ts`][1]

```typescript
export interface StateContext {
  setState(state: TrafficLightState): void;
}

export interface TrafficLightState {
  name: string;
  next(context: StateContext): string;
}

export class RedState implements TrafficLightState {
  readonly name = 'RED';
  next(context: StateContext): string {
    context.setState(new GreenState());
    return 'Changed from RED to GREEN';
  }
}

export class GreenState implements TrafficLightState {
  readonly name = 'GREEN';
  next(context: StateContext): string {
    context.setState(new YellowState());
    return 'Changed from GREEN to YELLOW';
  }
}
// ... YellowState transitions back to RedState

export class TrafficLight implements StateContext {
  private currentState: TrafficLightState = new RedState();
  setState(state: TrafficLightState): void { this.currentState = state; }
  change(): string { return this.currentState.next(this); }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type TrafficLightState interface {
	Name() string
	Next(context *TrafficLight) string
}

type RedState struct{}
func (r RedState) Name() string { return "RED" }
func (r RedState) Next(ctx *TrafficLight) string {
	ctx.SetState(GreenState{})
	return "Changed from RED to GREEN"
}

type GreenState struct{}
func (g GreenState) Name() string { return "GREEN" }
func (g GreenState) Next(ctx *TrafficLight) string {
	ctx.SetState(YellowState{})
	return "Changed from GREEN to YELLOW"
}
// ... YellowState transitions back to RedState

type TrafficLight struct{ state TrafficLightState }

func NewTrafficLight() *TrafficLight { return &TrafficLight{state: RedState{}} }
func (t *TrafficLight) SetState(s TrafficLightState) { t.state = s }
func (t *TrafficLight) Change() string { return t.state.Next(t) }
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`examples/python/src/design_patterns/patterns/behavioral/state.py`][2]

```python
from abc import ABC, abstractmethod

class TrafficLightState(ABC):
    @property
    @abstractmethod
    def name(self) -> str: pass

    @abstractmethod
    def next_state(self, context: "TrafficLight") -> str: pass

class RedState(TrafficLightState):
    @property
    def name(self) -> str: return "RED"
    def next_state(self, context: "TrafficLight") -> str:
        context.set_state(GreenState())
        return "Changed from RED to GREEN"

class GreenState(TrafficLightState):
    @property
    def name(self) -> str: return "GREEN"
    def next_state(self, context: "TrafficLight") -> str:
        context.set_state(YellowState())
        return "Changed from GREEN to YELLOW"

# ... YellowState transitions back to RedState

class TrafficLight:
    def __init__(self) -> None: self._state: TrafficLightState = RedState()
    def set_state(self, state: TrafficLightState) -> None: self._state = state
    def change(self) -> str: return self._state.next_state(self)
```

</TabItem>
<TabItem value="rust" label="Rust">

> Source: [`examples/rust/src/patterns/behavioral/state.rs`][3]

```rust
pub trait TrafficLightState {
    fn next_state(&self) -> Box<dyn TrafficLightState>;
    fn name(&self) -> &'static str;
}

pub struct RedLight;
impl TrafficLightState for RedLight {
    fn next_state(&self) -> Box<dyn TrafficLightState> { Box::new(GreenLight) }
    fn name(&self) -> &'static str { "RED" }
}

pub struct GreenLight;
impl TrafficLightState for GreenLight {
    fn next_state(&self) -> Box<dyn TrafficLightState> { Box::new(YellowLight) }
    fn name(&self) -> &'static str { "GREEN" }
}
// ... YellowLight transitions back to RedLight

pub struct TrafficLight { pub state: Box<dyn TrafficLightState> }

impl TrafficLight {
    pub fn new() -> Self { Self { state: Box::new(RedLight) } }
    pub fn change(&mut self) -> &'static str {
        let next = self.state.next_state();
        let name = next.name();
        self.state = next;
        name
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Order-fulfillment synergy example: [`examples/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderState.java`][4]

```java
public interface TrafficLightState {
    String getName();
    String next(TrafficLight context);
}

public class RedState implements TrafficLightState {
    public String getName() { return "RED"; }
    public String next(TrafficLight ctx) {
        ctx.setState(new GreenState());
        return "Changed from RED to GREEN";
    }
}

public class TrafficLight {
    private TrafficLightState state = new RedState();

    public void setState(TrafficLightState s) { this.state = s; }
    public String change() { return state.next(this); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

> Order-fulfillment synergy example: [`examples/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderState.kt`][5]

```kotlin
sealed interface TrafficLightState {
    val name: String
    fun next(light: TrafficLight): String
}

object RedState : TrafficLightState {
    override val name = "RED"
    override fun next(light: TrafficLight): String {
        light.state = GreenState
        return "Changed from RED to GREEN"
    }
}

object GreenState : TrafficLightState {
    override val name = "GREEN"
    override fun next(light: TrafficLight): String {
        light.state = RedState
        return "Changed from GREEN to RED"
    }
}

class TrafficLight {
    var state: TrafficLightState = RedState
    fun change(): String = state.next(this)
}
```

</TabItem>
</Tabs>


## Further Reading & References

- **Refactoring.Guru**: [State][6].
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (State, p. 305).
- **The Rust Book**: [Implementing an Object-Oriented Design Pattern (State)][7].

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/behavioral/state.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/behavioral/state.py
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/behavioral/state.rs
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderState.java
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/kotlin/src/main/kotlin/com/designpattern/synergies/order_fulfillment/OrderState.kt
[6]: https://refactoring.guru/design-patterns/state
[7]: https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html
