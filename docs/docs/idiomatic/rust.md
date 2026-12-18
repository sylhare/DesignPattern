---
id: rust
title: Rust Idiomatic Patterns
sidebar_label: Rust
description: "Idiomatic compile-time and memory-safe design patterns in Rust: Typestate, RAII Drop Guards, and the Newtype Pattern."
---

# Rust Idiomatic Patterns

Rust's ownership model, affine type system (move semantics),
and zero-cost abstractions enable safety and correctness guarantees at compile time that dynamically typed or
garbage-collected languages can only verify at runtime.


## 1. Typestate Pattern

### Intent & Problem
In classic object-oriented programming (e.g., the GoF State Pattern),
invalid operations are typically caught at runtime by throwing exceptions (e.g.,
attempting to publish an unapproved draft, or calling `.read()` on an uninitialized socket).

The **Typestate Pattern** leverages Rust's type system and move semantics to encode an entity's lifecycle state
directly into its type parameters. Transitions consume `self` by value,
making obsolete states inaccessible and enforcing valid state progressions at compile time.

### Implementation

> Source: [`examples/rust/src/patterns/idiomatic/typestate.rs`][1]

```rust
use std::marker::PhantomData;

pub struct Draft;
pub struct UnderReview;
pub struct Published;

pub struct Post<S> {
    title: String,
    content: String,
    _state: PhantomData<S>,
}

impl Post<Draft> {
    pub fn new(title: impl Into<String>, content: impl Into<String>) -> Self {
        Self { title: title.into(), content: content.into(), _state: PhantomData }
    }

    // Consumes Post<Draft> by value so it cannot be reused after transition
    pub fn submit_for_review(self) -> Post<UnderReview> {
        Post { title: self.title, content: self.content, _state: PhantomData }
    }
}

impl Post<UnderReview> {
    pub fn approve(self) -> Post<Published> {
        Post { title: self.title, content: self.content, _state: PhantomData }
    }
    // ... reject(self) -> Post<Draft>
}

impl Post<Published> {
    pub fn render(&self) -> String { format!("{}: {}", self.title, self.content) }
    // ... archive(self) -> Post<Archived>
}
```

### Usage & Compile-Time Guarantees

```rust
let draft = Post::<Draft>::new("Rust 2026", "Draft content");
let review = draft.submit_for_review();
// draft.edit("fails!"); // Compile error: use of moved value `draft`

let published = review.approve();
println!("{}", published.render());
// review.approve(); // Compile error: use of moved value `review`
```

### Comparison to GoF Patterns
- **GoF State Pattern**: In GoF, a Context delegates to a polymorphic `State` interface, and invalid transitions throw runtime `IllegalStateException`. In Rust's Typestate, invalid transitions are rejected by the compiler. Because phantom markers are zero-sized types (ZST), there is zero memory or pointer-chasing overhead.

### When to Use & When NOT to Use

#### When to Use
- Multi-step entity lifecycles where operations are strictly illegal until prerequisites complete (e.g. `Draft -> UnderReview -> Published`, raw socket -> connected socket -> authenticated session).
- Fluent builders that must guarantee mandatory configuration fields are populated before `.build()` is available.

#### When NOT to Use
- Highly cyclic or dynamic state machines where transitions bounce arbitrarily between states based on continuous external runtime inputs (prefer an `enum` with a transition function).


## 2. RAII Drop Guard Pattern

### Intent & Problem
Managing resources (file handles, database transactions, mutex locks,
temporary files) manually across error paths is error-prone. In languages without deterministic destruction,
developers must rely on `finally` blocks, `defer`, or `using` statements.

In Rust, **Resource Acquisition Is Initialization (RAII)** is guaranteed by the `Drop` trait.
When a guard leaves scope,whether normally or via early returns or panics,its `drop(&mut self)` method is
deterministically invoked.

### Implementation

> Source: [`examples/rust/src/patterns/idiomatic/raii_guard.rs`][2]

```rust
pub struct TransactionGuard<'a> {
    tx_id: String,
    committed: bool,
    journal: &'a mut Vec<String>,
}

impl<'a> TransactionGuard<'a> {
    pub fn begin(tx_id: impl Into<String>, journal: &'a mut Vec<String>) -> Self {
        let id = tx_id.into();
        journal.push(format!("BEGIN {id}"));
        Self { tx_id: id, committed: false, journal }
    }

    pub fn commit(mut self) {
        self.committed = true;
        self.journal.push(format!("COMMIT {}", self.tx_id));
    }
    // ... record(&mut self, op) in source
}

impl<'a> Drop for TransactionGuard<'a> {
    fn drop(&mut self) {
        if !self.committed {
            self.journal.push(format!("ROLLBACK {}", self.tx_id));
        }
    }
}
```

### Comparison to GoF Patterns
- **GoF Command / Memento Pattern**: GoF Command often includes an `undo()` method that must be manually invoked if an operation fails midway through execution. An RAII guard automatically rolls back state or releases locks if early return occurs, preventing resource leaks by design.

### When to Use & When NOT to Use

#### When to Use
- Managing scoped resources that require deterministic cleanup (e.g. database transactions, mutex locks, temporary directory cleanup).
- Guaranteeing rollback or audit logging on error, early return, or thread panic.

#### When NOT to Use
- Operations requiring asynchronous cleanup or complex user confirmation before release (cannot be handled inside synchronous `drop()`).


## 3. Newtype Pattern

### Intent & Problem
Type aliases (e.g.
`type UserId = u64; type OrderId = u64;`) in languages with structural or type-synonym systems do not create distinct
types. A function `fn process_order(user: UserId,
order: OrderId)` can accidentally be called with swapped arguments without compiler warning.

The **Newtype Pattern** wraps an existing type in a single-field tuple struct (`struct UserId(pub u64);`),
creating a distinct nominal type with zero runtime overhead.

### Implementation

> Source: [`examples/rust/src/patterns/idiomatic/newtype.rs`][3]

```rust
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct UserId(pub u64);

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct OrderId(pub u64);

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Email(String);

impl Email {
    pub fn parse(raw: impl Into<String>) -> Result<Self, &'static str> {
        let s = raw.into();
        let trimmed = s.trim();
        if !trimmed.contains('@') || !trimmed.contains('.') {
            return Err("Invalid email format");
        }
        Ok(Self(trimmed.to_lowercase()))
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}
```

### Comparison to GoF Patterns
- **GoF Adapter Pattern**: The newtype pattern acts as a lightweight, compile-time adapter for types, restricting or modifying available methods (encapsulation) without allocating a wrapper on the heap.

### When to Use & When NOT to Use

#### When to Use
- Distinguishing domain identifiers that share identical underlying primitives (`UserId(u64)` vs `OrderId(u64)`) to eliminate accidental argument swapping.
- Implementing external traits on external types without violating Rust's orphan rules.
- Enforcing domain invariants at creation time (`Email`, `PositiveAmount`).

#### When NOT to Use
- Simple internal variables or temporary scratchpad calculations where wrapping primitive values produces unnecessary dereference ceremony (`val.0`).


## Further Reading & References

- **The Rust Book**: [Encoding States and Behavior as Types][4] and [Running Code on Cleanup with the `Drop` Trait][5].
- **Rust Design Patterns**: [RAII with Guards][6] and [Newtype Idiom][7].

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/idiomatic/typestate.rs
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/idiomatic/raii_guard.rs
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/idiomatic/newtype.rs
[4]: https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html#encoding-states-and-behavior-as-types
[5]: https://doc.rust-lang.org/book/ch15-03-drop.html
[6]: https://rust-unofficial.github.io/patterns/patterns/behavioural/RAII.html
[7]: https://rust-unofficial.github.io/patterns/patterns/behavioural/newtype.html
