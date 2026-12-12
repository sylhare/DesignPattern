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
export interface Cloneable<T> {
  clone(): T;
}

export class DocumentPrototype implements Cloneable<DocumentPrototype> {
  constructor(
    public title: string,
    public content: string,
    public tags: string[] = [],
    public metadata: Record<string, unknown> = {}
  ) {}

  clone(): DocumentPrototype {
    return new DocumentPrototype(
      this.title,
      this.content,
      [...this.tags],
      JSON.parse(JSON.stringify(this.metadata))
    );
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type Prototype interface {
	Clone() Prototype
}

type Document struct {
	Title    string
	Content  string
	Tags     []string
	Metadata map[string]string
}

func (d *Document) Clone() *Document {
	tagsCopy := make([]string, len(d.Tags))
	copy(tagsCopy, d.Tags)

	metaCopy := make(map[string]string, len(d.Metadata))
	for k, v := range d.Metadata {
		metaCopy[k] = v
	}

	return &Document{
		Title:    d.Title,
		Content:  d.Content,
		Tags:     tagsCopy,
		Metadata: metaCopy,
	}
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import copy
from typing import Any, Dict, List, Optional

class DocumentPrototype:
    def __init__(
        self,
        title: str,
        content: str,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.title = title
        self.content = content
        self.tags = list(tags) if tags else []
        self.metadata = dict(metadata) if metadata else {}

    def clone(self) -> "DocumentPrototype":
        return DocumentPrototype(
            title=self.title,
            content=self.content,
            tags=copy.deepcopy(self.tags),
            metadata=copy.deepcopy(self.metadata),
        )
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;

#[derive(Clone, Debug, PartialEq)]
pub struct DocumentPrototype {
    pub title: String,
    pub content: String,
    pub tags: Vec<String>,
    pub metadata: HashMap<String, String>,
}

impl DocumentPrototype {
    pub fn new(title: &str, content: &str) -> Self {
        Self {
            title: title.to_string(),
            content: content.to_string(),
            tags: Vec::new(),
            metadata: HashMap::new(),
        }
    }
}
// Rust provides deep cloning natively via the standard `Clone` trait:
// let copy = original.clone();
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class DocumentPrototype implements Cloneable {
    private String title;
    private List<String> tags;
    private Map<String, String> metadata;

    public DocumentPrototype(String title, List<String> tags, Map<String, String> metadata) {
        this.title = title;
        this.tags = new ArrayList<>(tags);
        this.metadata = new HashMap<>(metadata);
    }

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
    val content: String,
    val tags: List<String> = emptyList(),
    val metadata: Map<String, String> = emptyMap()
) {
    // Kotlin data classes provide deep/shallow copy via copy()
    fun deepClone(): DocumentPrototype = copy(
        tags = tags.toList(),
        metadata = metadata.toMap()
    )
}
```

</TabItem>
</Tabs>
