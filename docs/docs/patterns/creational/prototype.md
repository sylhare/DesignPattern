---
id: prototype
title: Prototype Pattern
sidebar_label: Prototype
description: Creational pattern specifying the kinds of objects to create using a prototypical instance, creating new objects by copying this prototype.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Prototype Pattern

The **Prototype Pattern** is a creational design pattern that allows copying existing objects without making your code dependent on their concrete classes.

---

## Problem Solved & Intent

### Real-World Analogy

When you need twenty copies of a pre-formatted contract template, you do not retype the document from scratch each time. You duplicate the master copy and fill in the client-specific fields on each independent copy.

Direct object duplication via `new` operators requires knowing private state, nested references, and exact concrete types. If an object contains deep collections or configuration graphs, copying from the outside leads to leaky abstractions or shallow reference bugs.

The Prototype pattern solves this by:
- Declaring a common `clone()` interface on the object itself.
- Encapsulating the deep copying mechanics inside the class that owns the data.
- Enabling runtime composition of pre-configured prototype instances.

---

## Structural Diagram

```mermaid
classDiagram
    class Cloneable~T~ {
        <<interface>>
        +clone() T
    }

    class DocumentPrototype {
        +title: string
        +content: string
        +tags: string[]
        +metadata: Map
        +clone() DocumentPrototype
    }

    Cloneable <|.. DocumentPrototype
```

---

## When to Use & When NOT to Use

### When to Use
- When your code should not depend on the concrete classes of objects that you need to copy.
- When creating a new instance from scratch is costly (e.g. requires network/database initialization).
- When you want to reduce subclassing for object initialization variants.

### When NOT to Use
- When cloning complex circular reference graphs creates brittle or impossible clone routines.
- For simple value objects where standard copy semantics or spread operators suffice.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Cloneable<T> { clone(): T; }

export class DocumentPrototype implements Cloneable<DocumentPrototype> {
  constructor(
    public title: string,
    public tags: string[] = [],
    public metadata: Record<string, unknown> = {},
  ) {}

  clone(): DocumentPrototype {
    return new DocumentPrototype(
      this.title,
      [...this.tags],
      structuredClone(this.metadata),
    );
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type Prototype interface { Clone() Prototype }

type Document struct {
	Title    string
	Tags     []string
	Metadata map[string]string
}

func (d *Document) Clone() *Document {
	tagsCopy := append([]string(nil), d.Tags...)
	metaCopy := maps.Clone(d.Metadata)
	// ... deep-copy any nested mutable fields
	return &Document{Title: d.Title, Tags: tagsCopy, Metadata: metaCopy}
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import copy

class DocumentPrototype:
    def __init__(self, title: str, tags: list[str] | None = None, metadata: dict | None = None) -> None:
        self.title = title
        self.tags = list(tags or [])
        self.metadata = dict(metadata or {})

    def clone(self) -> "DocumentPrototype":
        # ... deep-copy mutable collections to isolate clones
        return copy.deepcopy(self)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
#[derive(Clone, Debug, PartialEq)]
pub struct DocumentPrototype {
    pub title: String,
    pub tags: Vec<String>,
    pub metadata: HashMap<String, String>,
}
// Rust derives deep cloning via the standard `Clone` trait:
// let copy = original.clone();
```

</TabItem>
<TabItem value="java" label="Java">

```java
public class DocumentPrototype implements Cloneable {
    private String title;
    private List<String> tags;
    private Map<String, String> metadata;
    // ... constructor defensively copies tags and metadata

    @Override
    public DocumentPrototype clone() {
        return new DocumentPrototype(this.title, this.tags, this.metadata);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
data class DocumentPrototype(
    val title: String,
    val tags: List<String> = emptyList(),
    val metadata: Map<String, String> = emptyMap(),
) {
    fun deepClone(): DocumentPrototype = copy(
        tags = tags.toList(),
        metadata = metadata.toMap(),
    )
}
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/creational/prototype.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/creational/prototype.ts)
- **Python**: [`python/src/design_patterns/patterns/creational/prototype.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/creational/prototype.py)
- **Java**: [`ShapeCache.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/Prototype/ShapeCache.java), [`PrototypeDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/Prototype/PrototypeDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Prototype](https://refactoring.guru/design-patterns/prototype)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 117-126.
- [Python Documentation: `copy` module](https://docs.python.org/3/library/copy.html)
- [Rust Standard Library: `std::clone::Clone`](https://doc.rust-lang.org/std/clone/trait.Clone.html)
