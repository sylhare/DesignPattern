---
id: composite
title: Composite Pattern
sidebar_label: Composite
description: Structural pattern composing objects into tree structures to represent part-whole hierarchies.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Composite Pattern

The **Composite Pattern** is a structural design pattern that lets you compose objects into tree structures to represent part-whole hierarchies. Composite allows clients to treat individual objects and compositions of objects uniformly.

---

## Problem Solved & Intent

In hierarchical models like file systems, GUI component trees, or corporate organizational charts, client code often needs to distinguish between leaf nodes (e.g. `File`) and branch containers (e.g. `Directory`). Checking node types and casting before performing operations (such as calculating size or rendering) scatters brittle branching throughout clients.

The Composite pattern solves this by:
- Defining a unified component interface common to both leaf and composite elements.
- Allowing composite nodes to contain collections of components and delegate calls recursively.
- Treating single objects and entire trees interchangeably from the caller's perspective.

---

## Structural Diagram

```mermaid
classDiagram
    class FileSystemNode {
        <<interface>>
        +getName() string
        +getSize() int
    }

    class FileNode {
        -name: string
        -size: int
        +getName() string
        +getSize() int
    }

    class DirectoryNode {
        -name: string
        -children: FileSystemNode[]
        +getName() string
        +getSize() int
        +add(child: FileSystemNode)
        +remove(child: FileSystemNode)
    }

    FileSystemNode <|.. FileNode
    FileSystemNode <|.. DirectoryNode
    DirectoryNode o--> FileSystemNode : children
```

---

## When to Use & When NOT to Use

### When to Use
- When you need to implement a tree-like object structure (menus, documents, file systems, organizational trees).
- When you want client code to treat simple and complex elements uniformly.

### When NOT to Use
- When components have substantially different capabilities and forcing a common interface produces empty, stubbed, or throwing methods.
- When the structure is purely flat without nesting.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface FileSystemNode {
  getName(): string;
  getSize(): number;
}

export class FileNode implements FileSystemNode {
  constructor(private readonly name: string, private readonly size: number) {}
  getName(): string { return this.name; }
  getSize(): number { return this.size; }
}

export class DirectoryNode implements FileSystemNode {
  private readonly children: FileSystemNode[] = [];
  constructor(private readonly name: string) {}

  getName(): string { return this.name; }
  add(child: FileSystemNode): this { this.children.push(child); return this; }
  getSize(): number {
    return this.children.reduce((acc, c) => acc + c.getSize(), 0);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

type FileSystemNode interface {
	GetName() string
	GetSize() int
}

type FileNode struct {
	name string
	size int
}

func (f *FileNode) GetName() string { return f.name }
func (f *FileNode) GetSize() int    { return f.size }

type DirectoryNode struct {
	name     string
	children []FileSystemNode
}

func (d *DirectoryNode) GetName() string { return d.name }
func (d *DirectoryNode) Add(child FileSystemNode) { d.children = append(d.children, child) }
func (d *DirectoryNode) GetSize() int {
	total := 0
	for _, c := range d.children {
		total += c.GetSize()
	}
	return total
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
from typing import List

class FileSystemNode(ABC):
    @abstractmethod
    def get_name(self) -> str: pass
    @abstractmethod
    def get_size(self) -> int: pass

class FileNode(FileSystemNode):
    def __init__(self, name: str, size: int) -> None:
        self._name = name
        self._size = size
    def get_name(self) -> str: return self._name
    def get_size(self) -> int: return self._size

class DirectoryNode(FileSystemNode):
    def __init__(self, name: str) -> None:
        self._name = name
        self._children: List[FileSystemNode] = []
    def get_name(self) -> str: return self._name
    def add(self, child: FileSystemNode) -> "DirectoryNode":
        self._children.append(child)
        return self
    def get_size(self) -> int:
        return sum(child.get_size() for child in self._children)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait FileSystemNode {
    fn name(&self) -> &str;
    fn size(&self) -> usize;
}

pub struct FileNode {
    pub name: String,
    pub size: usize,
}

impl FileSystemNode for FileNode {
    fn name(&self) -> &str { &self.name }
    fn size(&self) -> usize { self.size }
}

pub struct DirectoryNode {
    pub name: String,
    pub children: Vec<Box<dyn FileSystemNode>>,
}

impl FileSystemNode for DirectoryNode {
    fn name(&self) -> &str { &self.name }
    fn size(&self) -> usize { self.children.iter().map(|c| c.size()).sum() }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.ArrayList;
import java.util.List;

public interface FileSystemNode {
    String getName();
    int getSize();
}

public class DirectoryNode implements FileSystemNode {
    private final String name;
    private final List<FileSystemNode> children = new ArrayList<>();

    public DirectoryNode(String name) { this.name = name; }
    public String getName() { return name; }
    public void add(FileSystemNode child) { children.add(child); }
    public int getSize() {
        return children.stream().mapToInt(FileSystemNode::getSize).sum();
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface FileSystemNode {
    val name: String
    val size: Int
}

class FileNode(override val name: String, override val size: Int) : FileSystemNode

class DirectoryNode(override val name: String) : FileSystemNode {
    private val children = mutableListOf<FileSystemNode>()
    fun add(child: FileSystemNode) = children.add(child)
    override val size: Int get() = children.sumOf { it.size }
}
```

</TabItem>
</Tabs>
