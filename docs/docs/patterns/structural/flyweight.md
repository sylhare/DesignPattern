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

### Real-World Analogy

A printed book uses the letter "e" tens of thousands of times, yet a font file only stores the glyph outline for "e" once. Each character on the page only records its position and size while pointing back to that single shared glyph definition.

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
  constructor(readonly name: string, readonly color: string, readonly texture: string) {}
  draw(x: number, y: number): string { /* ... render using extrinsic (x, y) */ return `${this.name}@(${x},${y})`; }
}

export class TreeFactory {
  private static pool = new Map<string, TreeType>();

  static getTreeType(name: string, color: string, texture: string): TreeType {
    const key = `${name}_${color}_${texture}`;
    if (!this.pool.has(key)) this.pool.set(key, new TreeType(name, color, texture));
    return this.pool.get(key)!;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type TreeType struct { Name, Color, Texture string }
// ... func (t *TreeType) Draw(x, y int) string

type TreeFactory struct { types map[string]*TreeType }

func (f *TreeFactory) GetTreeType(name, color, texture string) *TreeType {
	key := fmt.Sprintf("%s_%s_%s", name, color, texture)
	if _, ok := f.types[key]; !ok {
		f.types[key] = &TreeType{Name: name, Color: color, Texture: texture}
	}
	return f.types[key]
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
class TreeType:
    def __init__(self, name: str, color: str, texture: str) -> None:
        self.name, self.color, self.texture = name, color, texture
    # ... draw(self, x: int, y: int) -> str

class TreeFactory:
    _types: dict[str, TreeType] = {}

    @classmethod
    def get_tree_type(cls, name: str, color: str, texture: str) -> TreeType:
        key = f"{name}_{color}_{texture}"
        return cls._types.setdefault(key, TreeType(name, color, texture))
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct TreeType { pub name: String, pub color: String, pub texture: String }
// ... impl TreeType { pub fn draw(&self, x: i32, y: i32) -> String }

pub struct TreeFactory { types: HashMap<String, Arc<TreeType>> }

impl TreeFactory {
    pub fn get_tree_type(&mut self, name: &str, color: &str, texture: &str) -> Arc<TreeType> {
        let key = format!("{name}_{color}_{texture}");
        self.types.entry(key).or_insert_with(|| Arc::new(TreeType {
            name: name.into(), color: color.into(), texture: texture.into(),
        })).clone()
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public record TreeType(String name, String color) {
    // ... draw(int x, int y)
}

class TreeFactory {
    private static final Map<String, TreeType> types = new HashMap<>();

    public static TreeType getTreeType(String name, String color) {
        return types.computeIfAbsent(name + "_" + color, k -> new TreeType(name, color));
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
data class TreeType(val name: String, val color: String) {
    // ... fun draw(x: Int, y: Int): String
}

object TreeFactory {
    private val types = mutableMapOf<String, TreeType>()

    fun getTreeType(name: String, color: String): TreeType =
        types.getOrPut("$name-$color") { TreeType(name, color) }
}
```

</TabItem>
</Tabs>

### Full Runnable Code

- **Java**: [`FlyweightDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/flyweight/FlyweightDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Flyweight](https://refactoring.guru/design-patterns/flyweight)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 195-206.
- [Java SE API: `Integer.valueOf(int)`](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#valueOf(int)) (caches `-128` to `127` as flyweights)
