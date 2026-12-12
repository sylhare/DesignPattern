---
id: flyweight
title: Flyweight Pattern
sidebar_label: Flyweight
description: Structural pattern minimizing memory usage by sharing as much data as possible with similar objects.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Flyweight Pattern

The **Flyweight Pattern** is a structural design pattern that lets you fit more objects into the available RAM by sharing common parts of state among multiple objects instead of keeping all of the data in each object.

---

## Problem Solved & Intent

Rendering millions of particle effects, trees in a game world, or characters in a text document requires immense RAM if each instance stores full textures, fonts, and geometry. However, most of this state is identical across instances.

The Flyweight pattern divides object state into two parts:
1. **Intrinsic State**: Constant, read-only data shared across all instances (e.g., texture, font family, color schema), stored inside the Flyweight.
2. **Extrinsic State**: Context-dependent, unique data passed into flyweight methods from the outside (e.g., coordinates `(x, y)`, velocity).

---

## Structural Diagram

```mermaid
classDiagram
    class TreeType {
        -name: string
        -color: string
        -texture: string
        +draw(x: int, y: int)
    }

    class TreeFactory {
        -treeTypes: Map
        +getTreeType(name, color, texture) TreeType
    }

    class Tree {
        -x: int
        -y: int
        -type: TreeType
        +draw()
    }

    Tree --> TreeType : references intrinsic state
    TreeFactory o--> TreeType : pools & caches
```

---

## When to Use & When NOT to Use

### When to Use
- When your program needs to spawn a huge number of similar objects.
- When available RAM is strained by redundant duplicate data.
- When an object's state can easily be extracted into shared intrinsic data and contextual extrinsic data.

### When NOT to Use
- When your system has plenty of memory or only manages dozens/hundreds of instances.
- When the CPU overhead of looking up flyweights in a registry outweighs memory savings.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class TreeType {
  constructor(
    public readonly name: string,
    public readonly color: string,
    public readonly texture: string
  ) {}

  draw(x: number, y: number): string {
    return `Drawing ${this.color} ${this.name} at (${x}, ${y})`;
  }
}

export class TreeFactory {
  private static treeTypes: Map<string, TreeType> = new Map();

  static getTreeType(name: string, color: string, texture: string): TreeType {
    const key = `${name}_${color}_${texture}`;
    if (!this.treeTypes.has(key)) {
      this.treeTypes.set(key, new TreeType(name, color, texture));
    }
    return this.treeTypes.get(key)!;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "fmt"

type TreeType struct {
	Name    string
	Color   string
	Texture string
}

func (t *TreeType) Draw(x, y int) string {
	return fmt.Sprintf("Drawing %s %s at (%d, %d)", t.Color, t.Name, x, y)
}

type TreeFactory struct {
	types map[string]*TreeType
}

func NewTreeFactory() *TreeFactory {
	return &TreeFactory{types: make(map[string]*TreeType)}
}

func (f *TreeFactory) GetTreeType(name, color, texture string) *TreeType {
	key := fmt.Sprintf("%s_%s_%s", name, color, texture)
	if _, exists := f.types[key]; !exists {
		f.types[key] = &TreeType{Name: name, Color: color, Texture: texture}
	}
	return f.types[key]
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from typing import Dict

class TreeType:
    def __init__(self, name: str, color: str, texture: str) -> None:
        self.name = name
        self.color = color
        self.texture = texture

    def draw(self, x: int, y: int) -> str:
        return f"Drawing {self.color} {self.name} at ({x}, {y})"

class TreeFactory:
    _types: Dict[str, TreeType] = {}

    @classmethod
    def get_tree_type(cls, name: str, color: str, texture: str) -> TreeType:
        key = f"{name}_{color}_{texture}"
        if key not in cls._types:
            cls._types[key] = TreeType(name, color, texture)
        return cls._types[key]
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;
use std::sync::Arc;

pub struct TreeType {
    pub name: String,
    pub color: String,
    pub texture: String,
}

impl TreeType {
    pub fn draw(&self, x: i32, y: i32) -> String {
        format!("Drawing {} {} at ({}, {})", self.color, self.name, x, y)
    }
}

pub struct TreeFactory {
    types: HashMap<String, Arc<TreeType>>,
}

impl TreeFactory {
    pub fn new() -> Self { Self { types: HashMap::new() } }

    pub fn get_tree_type(&mut self, name: &str, color: &str, texture: &str) -> Arc<TreeType> {
        let key = format!("{}_{}_{}", name, color, texture);
        self.types.entry(key).or_insert_with(|| Arc::new(TreeType {
            name: name.to_string(),
            color: color.to_string(),
            texture: texture.to_string(),
        })).clone()
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.HashMap;
import java.util.Map;

public class TreeType {
    private final String name;
    private final String color;

    public TreeType(String name, String color) {
        this.name = name;
        this.color = color;
    }

    public String draw(int x, int y) {
        return "Drawing " + color + " " + name + " at (" + x + ", " + y + ")";
    }
}

class TreeFactory {
    private static final Map<String, TreeType> types = new HashMap<>();

    public static TreeType getTreeType(String name, String color) {
        String key = name + "_" + color;
        return types.computeIfAbsent(key, k -> new TreeType(name, color));
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
data class TreeType(val name: String, val color: String) {
    fun draw(x: Int, y: Int): String = "Drawing $color $name at ($x, $y)"
}

object TreeFactory {
    private val types = mutableMapOf<String, TreeType>()

    fun getTreeType(name: String, color: String): TreeType =
        types.getOrPut("$name-$color") { TreeType(name, color) }
}
```

</TabItem>
</Tabs>
