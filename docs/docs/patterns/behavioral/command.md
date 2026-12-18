---
id: command
title: Command Pattern
sidebar_label: Command
description: Behavioral pattern turning a request into a stand-alone object containing all information about the request.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Command Pattern

The **Command Pattern** is a behavioral design pattern that turns a request into a stand-alone object that contains all information about the request. This transformation lets you pass requests as method arguments, delay or queue a request's execution, and support undoable operations.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a diner writing down a meal order on a paper slip. The waiter hands that slip to the kitchen without knowing how to cook, the kitchen can queue slips in order, and if a diner cancels a dish, the slip can be pulled off the rail before it is plated.

Directly binding UI buttons, CLI commands, or HTTP endpoints to receiver logic tightly couples the triggering mechanisms to business logic. Furthermore, operations that require audit logs, transactional rollback (`undo`/`redo`), or deferred asynchronous queueing cannot be easily implemented if actions are merely method calls.

The Command pattern solves this by:
- Encapsulating an action and its parameters into a command object implementing `execute()` and `undo()`.
- Decoupling the invoker (e.g. GUI button, scheduler) from the receiver (business model).
- Storing executed commands in a history stack to enable arbitrary undo/redo sequences.

---

## Structural Diagram

```mermaid
classDiagram
    class Command {
        <<interface>>
        +execute()
        +undo()
    }

    class AppendTextCommand {
        -document: TextDocument
        -text: string
        +execute()
        +undo()
    }

    class TextDocument {
        -content: string
        +append(text: string)
        +deleteEnd(length: int)
        +getText() string
    }

    class CommandHistory {
        -history: Command[]
        +executeCommand(command: Command)
        +undo() boolean
    }

    Command <|.. AppendTextCommand
    AppendTextCommand --> TextDocument : receiver
    CommandHistory o--> Command : invoker
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to parameterize UI elements or controllers with operations.
- When you need to queue operations, schedule their execution, or execute them remotely.
- When you need to implement reversible operations (undo/redo mechanics).

### When NOT to Use
- When simple direct method calls suffice and undo/queue capabilities are never needed.
- When every single action requires creating a boilerplate command class without adding value.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`typescript/src/patterns/behavioral/command.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/behavioral/command.ts)

```typescript
export interface Command {
  execute(): void;
  undo(): void;
}

export class TextDocument {
  private content = '';
  append(text: string): void { this.content += text; }
  deleteEnd(len: number): void { this.content = this.content.slice(0, Math.max(0, this.content.length - len)); }
  getText(): string { return this.content; }
}

export class AppendTextCommand implements Command {
  constructor(private doc: TextDocument, private text: string) {}
  execute(): void { this.doc.append(this.text); }
  undo(): void { this.doc.deleteEnd(this.text.length); }
}

export class CommandHistory {
  private history: Command[] = [];
  executeCommand(cmd: Command): void { cmd.execute(); this.history.push(cmd); }
  undo(): boolean {
    const cmd = this.history.pop();
    if (!cmd) return false;
    cmd.undo();
    return true;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`go/pkg/patterns/behavioral/command.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/behavioral/command.go)

```go
package patterns

type Command interface {
	Execute()
	Undo()
}

type TextDocument struct {
	content string
}

func (d *TextDocument) Append(s string) { d.content += s }
func (d *TextDocument) DeleteEnd(n int) {
	if n >= len(d.content) { d.content = ""; return }
	d.content = d.content[:len(d.content)-n]
}
func (d *TextDocument) GetText() string { return d.content }

type AppendTextCommand struct {
	doc  *TextDocument
	text string
}

func (c *AppendTextCommand) Execute() { c.doc.Append(c.text) }
func (c *AppendTextCommand) Undo()    { c.doc.DeleteEnd(len(c.text)) }
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`python/src/design_patterns/patterns/behavioral/command.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/behavioral/command.py)

```python
from abc import ABC, abstractmethod
from typing import List

class Command(ABC):
    @abstractmethod
    def execute(self) -> None: pass
    @abstractmethod
    def undo(self) -> None: pass

class TextDocument:
    def __init__(self) -> None: self.content = ""
    def append(self, t: str) -> None: self.content += t
    def delete_end(self, n: int) -> None: self.content = self.content[:-n] if n <= len(self.content) else ""

class AppendTextCommand(Command):
    def __init__(self, doc: TextDocument, text: str) -> None:
        self.doc = doc
        self.text = text
    def execute(self) -> None: self.doc.append(self.text)
    def undo(self) -> None: self.doc.delete_end(len(self.text))
```

</TabItem>
<TabItem value="rust" label="Rust">

> Source: [`rust/src/patterns/behavioral/command.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/behavioral/command.rs)

```rust
pub struct TextDocument {
    pub content: String,
}

pub trait Command {
    fn execute(&mut self, doc: &mut TextDocument);
    fn undo(&mut self, doc: &mut TextDocument);
}

pub struct AppendTextCommand {
    pub text: String,
}

impl Command for AppendTextCommand {
    fn execute(&mut self, doc: &mut TextDocument) {
        doc.content.push_str(&self.text);
    }
    fn undo(&mut self, doc: &mut TextDocument) {
        let new_len = doc.content.len().saturating_sub(self.text.len());
        doc.content.truncate(new_len);
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/command/CommandDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/command/CommandDemo.java)

```java
public interface Command {
    void execute();
    void undo();
}

public class TextDocument {
    private final StringBuilder content = new StringBuilder();
    public void append(String s) { content.append(s); }
    public void deleteEnd(int n) { content.setLength(Math.max(0, content.length() - n)); }
    public String getText() { return content.toString(); }
}

public class AppendTextCommand implements Command {
    private final TextDocument doc;
    private final String text;
    public AppendTextCommand(TextDocument doc, String text) { this.doc = doc; this.text = text; }
    public void execute() { doc.append(text); }
    public void undo() { doc.deleteEnd(text.length()); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Command {
    fun execute()
    fun undo()
}

class TextDocument {
    var content = ""
    fun append(s: String) { content += s }
    fun deleteEnd(n: Int) { content = content.dropLast(n) }
}

class AppendCommand(
    private val doc: TextDocument,
    private val text: String
) : Command {
    override fun execute() = doc.append(text)
    override fun undo() = doc.deleteEnd(text.length)
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Command](https://refactoring.guru/design-patterns/command).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Command, p. 233).
