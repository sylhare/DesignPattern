---
id: iterator
title: Iterator Pattern
sidebar_label: Iterator
description: Behavioral pattern providing a way to access elements of an aggregate object sequentially without exposing its underlying representation.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Iterator Pattern

The **Iterator Pattern** is a behavioral design pattern that lets you traverse elements of a collection without exposing its underlying representation (list, stack, tree, graph, etc.).

---

## Problem Solved & Intent

### Real-World Analogy

Think of a TV remote's "Next Channel" button. You press the same button to step through channels one by one without needing to know whether they are stored on a cable box, a satellite dish, or a streaming app.

Collections store data in diverse structures (arrays, linked lists, trees, hash maps). If client code directly accesses underlying pointers or indexing, two problems arise:
1. Client code is tightly coupled to the storage structure.
2. Multiple simultaneous traversals with independent positions become difficult or dangerous.

The Iterator pattern solves this by:
- Extracting traversal logic into separate iterator objects.
- Providing standard traversal methods (`hasNext()`, `next()`, `current()`).
- Allowing multiple iterators to traverse the same collection independently.

---

## Structural Diagram

```mermaid
classDiagram
    class Iterator~T~ {
        <<interface>>
        +hasNext() boolean
        +next() T
        +current() T
    }

    class Aggregate~T~ {
        <<interface>>
        +createIterator() Iterator~T~
    }

    class ArrayIterator~T~ {
        -items: T[]
        -index: int
        +hasNext() boolean
        +next() T
        +current() T
    }

    class ItemCollection~T~ {
        -items: T[]
        +add(item: T)
        +createIterator() Iterator~T~
    }

    Iterator <|.. ArrayIterator
    Aggregate <|.. ItemCollection
    ItemCollection ..> ArrayIterator : instantiates
```

---

## When to Use & When NOT to Use

### When to Use
- When your collection has a complex data structure under the hood, but you want to hide its complexity from clients.
- To reduce duplication of traversal code across your app.
- When you want your code to be able to traverse different data structures using a unified interface.

### When NOT to Use
- When working with simple linear arrays in languages that already provide native loops and generator expressions.
- When traversing requires non-sequential random-access operations.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`typescript/src/patterns/behavioral/iterator.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/behavioral/iterator.ts)

```typescript
export interface CustomIterator<T> {
  hasNext(): boolean;
  next(): T | null;
  current(): T | null;
}

export class ArrayIterator<T> implements CustomIterator<T> {
  private index: number = 0;
  constructor(private readonly items: T[]) {}

  hasNext(): boolean { return this.index < this.items.length; }
  next(): T | null {
    return this.hasNext() ? this.items[this.index++] : null;
  }
  current(): T | null {
    return this.index < this.items.length ? this.items[this.index] : null;
  }
}

export class ItemCollection<T> {
  private items: T[] = [];
  add(item: T): this { this.items.push(item); return this; }
  createIterator(): CustomIterator<T> {
    return new ArrayIterator([...this.items]);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type Iterator[T any] interface {
	HasNext() bool
	Next() (T, bool)
}

type SliceIterator[T any] struct {
	items []T
	index int
}

func NewSliceIterator[T any](items []T) *SliceIterator[T] {
	return &SliceIterator[T]{items: items, index: 0}
}

func (s *SliceIterator[T]) HasNext() bool {
	return s.index < len(s.items)
}

func (s *SliceIterator[T]) Next() (T, bool) {
	if s.HasNext() {
		val := s.items[s.index]
		s.index++
		return val, true
	}
	var zero T
	return zero, false
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`python/src/design_patterns/patterns/behavioral/iterator.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/behavioral/iterator.py)

```python
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")

class CustomIterator(Generic[T]):
    def __init__(self, items: List[T]) -> None:
        self._items = list(items)
        self._index = 0

    def has_next(self) -> bool:
        return self._index < len(self._items)

    def next(self) -> Optional[T]:
        if self.has_next():
            item = self._items[self._index]
            self._index += 1
            return item
        return None

# Note: In modern Python, implementing __iter__ and __next__
# integrates directly with Python's native `for item in collection:` protocol.
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct ItemIterator<T> {
    items: Vec<T>,
    index: usize,
}

impl<T: Clone> Iterator for ItemIterator<T> {
    type Item = T;

    fn next(&mut self) -> Option<Self::Item> {
        if self.index < self.items.len() {
            let item = self.items[self.index].clone();
            self.index += 1;
            Some(item)
        } else {
            None
        }
    }
}
// Rust's standard `Iterator` trait powers `for item in iter` and iter adapter combinators.
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/iterator/IteratorDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/iterator/IteratorDemo.java)

```java
import java.util.List;
import java.util.Iterator;

public class ItemCollection<T> implements Iterable<T> {
    private final List<T> items;

    public ItemCollection(List<T> items) {
        this.items = List.copyOf(items);
    }

    @Override
    public Iterator<T> iterator() {
        return items.iterator();
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
class ItemCollection<T>(private val items: List<T>) : Iterable<T> {
    override fun iterator(): Iterator<T> = items.iterator()
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Iterator](https://refactoring.guru/design-patterns/iterator).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Iterator, p. 257).
- **Rust Book**: [Processing a Series of Items with Iterators](https://doc.rust-lang.org/book/ch13-02-iterators.html).
