---
id: interpreter
title: Interpreter Pattern
sidebar_label: Interpreter
description: Behavioral pattern defining a grammatical representation for a language along with an interpreter to evaluate sentences.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Interpreter Pattern

The **Interpreter Pattern** is a behavioral design pattern that defines a grammatical representation for a language and provides an interpreter to deal with this grammar.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a musician reading sheet music. Each symbol—a note, a sharp, a rest, or a repeat sign—has a small, fixed rule for how to play it. By reading the symbols in order and combining them, the musician turns written notation into live sound.

Applications that require evaluating domain-specific languages (DSLs), mathematical formulas, search queries, or validation rule engines struggle when expression parsing and evaluation are hardcoded into procedural scripts.

The Interpreter pattern solves this by:
- Defining an abstract syntax tree (AST) where each grammar rule is represented by a class.
- Providing a common `interpret(context)` interface across all expression nodes.
- Combining terminal expressions (primitives/literals) and non-terminal expressions (operators like AND, OR, ADD) recursively.

---

## Structural Diagram

```mermaid
classDiagram
    class Expression {
        <<interface>>
        +interpret(context: Map) boolean
    }

    class TerminalExpression {
        -data: string
        +interpret(context: Map) boolean
    }

    class OrExpression {
        -expr1: Expression
        -expr2: Expression
        +interpret(context: Map) boolean
    }

    class AndExpression {
        -expr1: Expression
        -expr2: Expression
        +interpret(context: Map) boolean
    }

    Expression <|.. TerminalExpression
    Expression <|.. OrExpression
    Expression <|.. AndExpression
    OrExpression o--> Expression : evaluates
    AndExpression o--> Expression : evaluates
```

---

## When to Use & When NOT to Use

### When to Use
- When defining simple domain-specific rule engines (e.g. SQL-like filters, search query evaluators).
- When grammar is relatively simple and efficiency is not a critical bottleneck.
- When an abstract syntax tree (AST) can easily be traversed recursively.

### When NOT to Use
- When grammar is complex with thousands of production rules (use parser generators like ANTLR or Lex/Yacc).
- When high performance parsing/evaluation is critical, as recursive object trees incur high invocation overhead.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Expression {
  interpret(context: string): boolean;
}

export class TerminalExpression implements Expression {
  constructor(private data: string) {}
  interpret(context: string): boolean {
    return context.includes(this.data);
  }
}

export class OrExpression implements Expression {
  constructor(private expr1: Expression, private expr2: Expression) {}
  interpret(context: string): boolean {
    return this.expr1.interpret(context) || this.expr2.interpret(context);
  }
}

export class AndExpression implements Expression {
  constructor(private expr1: Expression, private expr2: Expression) {}
  interpret(context: string): boolean {
    return this.expr1.interpret(context) && this.expr2.interpret(context);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "strings"

type Expression interface {
	Interpret(context string) bool
}

type TerminalExpression struct {
	data string
}

func NewTerminalExpression(data string) *TerminalExpression {
	return &TerminalExpression{data: data}
}

func (t *TerminalExpression) Interpret(context string) bool {
	return strings.Contains(context, t.data)
}

type OrExpression struct {
	expr1 Expression
	expr2 Expression
}

func (o *OrExpression) Interpret(context string) bool {
	return o.expr1.Interpret(context) || o.expr2.Interpret(context)
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class Expression(ABC):
    @abstractmethod
    def interpret(self, context: str) -> bool: pass

class TerminalExpression(Expression):
    def __init__(self, data: str) -> None:
        self.data = data
    def interpret(self, context: str) -> bool:
        return self.data in context

class OrExpression(Expression):
    def __init__(self, expr1: Expression, expr2: Expression) -> None:
        self.expr1 = expr1
        self.expr2 = expr2
    def interpret(self, context: str) -> bool:
        return self.expr1.interpret(context) or self.expr2.interpret(context)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait Expression {
    fn interpret(&self, context: &str) -> bool;
}

pub struct TerminalExpression {
    pub data: String,
}

impl Expression for TerminalExpression {
    fn interpret(&self, context: &str) -> bool {
        context.contains(&self.data)
    }
}

pub struct OrExpression<E1: Expression, E2: Expression> {
    pub expr1: E1,
    pub expr2: E2,
}

impl<E1: Expression, E2: Expression> Expression for OrExpression<E1, E2> {
    fn interpret(&self, context: &str) -> bool {
        self.expr1.interpret(context) || self.expr2.interpret(context)
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/interpreter/InterpreterDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/interpreter/InterpreterDemo.java)

```java
public interface Expression {
    boolean interpret(String context);
}

public class TerminalExpression implements Expression {
    private final String data;
    public TerminalExpression(String data) { this.data = data; }
    public boolean interpret(String context) { return context.contains(data); }
}

public class OrExpression implements Expression {
    private final Expression expr1;
    private final Expression expr2;
    public OrExpression(Expression e1, Expression e2) { this.expr1 = e1; this.expr2 = e2; }
    public boolean interpret(String context) {
        return expr1.interpret(context) || expr2.interpret(context);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface Expression {
    fun interpret(context: String): Boolean
}

class TerminalExpression(private val data: String) : Expression {
    override fun interpret(context: String) = context.contains(data)
}

class OrExpression(
    private val expr1: Expression,
    private val expr2: Expression
) : Expression {
    override fun interpret(context: String) =
        expr1.interpret(context) || expr2.interpret(context)
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Interpreter, p. 243).
- **SourceMaking**: [Interpreter Design Pattern](https://sourcemaking.com/design_patterns/interpreter).
