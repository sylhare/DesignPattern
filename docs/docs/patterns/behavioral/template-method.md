---
id: template-method
title: Template Method Pattern
sidebar_label: Template Method
description: Behavioral pattern defining the skeleton of an algorithm in the superclass but letting subclasses override specific steps of the algorithm without changing its structure.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Template Method Pattern

The **Template Method Pattern** is a behavioral design pattern that defines the skeleton of an algorithm in the superclass but lets subclasses override specific steps of the algorithm without changing its overall structure.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a standardized home-building plan. Every house follows the same sequence—pour the foundation, frame the walls, install the roof, and wire the rooms—while individual buyers customize specific steps such as choosing brick or timber walls and tile or metal roofing.

When multiple components execute a similar sequence of steps (e.g. data mining pipelines: `openFile()` -> `extractData()` -> `parseData()` -> `generateReport()` -> `closeFile()`), implementing the entire workflow independently in each subclass causes widespread code duplication. Minor variations between PDF, CSV, and Doc mining would clone the entire orchestration logic.

The Template Method solves this by:
- Breaking the algorithm into a series of steps.
- Turning these steps into methods inside an abstract base class.
- Providing a template method that calls these steps in a fixed order.
- Making invariant steps concrete while declaring variant steps abstract (or providing default hook implementations).

---

## Structural Diagram

```mermaid
classDiagram
    class DataMiner {
        <<abstract>>
        +mine(path: string) void
        #openFile(path: string)* void
        #extractData()* string
        #parseData(raw: string)* void
        #closeFile(path: string) void
    }

    class CSVDataMiner {
        #openFile(path: string) void
        #extractData() string
        #parseData(raw: string) void
    }

    class PDFDataMiner {
        #openFile(path: string) void
        #extractData() string
        #parseData(raw: string) void
    }

    DataMiner <|-- CSVDataMiner
    DataMiner <|-- PDFDataMiner
```

---

## When to Use & When NOT to Use

### When to Use
- When you want to let clients extend only particular steps of an algorithm, but not the whole algorithm or its structure.
- When you have several classes that contain almost identical algorithms with some minor differences.
- When refactoring duplicate workflows into a reusable framework.

### When NOT to Use
- When every step varies completely across subclasses (little or no common structure).
- When inheritance hierarchies become rigid and brittle (composition with Strategy may be preferable).

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export abstract class DataMiner {
  // Template method defining algorithm skeleton
  mine(path: string): string[] {
    this.openFile(path);
    const raw = this.extractData();
    const records = this.parseData(raw);
    this.closeFile(path);
    return records;
  }

  protected abstract openFile(path: string): void;
  protected abstract extractData(): string;
  protected abstract parseData(raw: string): string[];
  protected closeFile(path: string): void {
    // Default hook implementation
  }
}

export class CSVDataMiner extends DataMiner {
  protected openFile(path: string): void {}
  protected extractData(): string { return 'col1,col2\nval1,val2'; }
  protected parseData(raw: string): string[] { return raw.split('\n'); }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "strings"

type MinerOperations interface {
	OpenFile(path string)
	ExtractData() string
	ParseData(raw string) []string
	CloseFile(path string)
}

// DataMiner implements template method orchestration in Go via composition
type DataMiner struct {
	ops MinerOperations
}

func NewDataMiner(ops MinerOperations) *DataMiner {
	return &DataMiner{ops: ops}
}

func (d *DataMiner) Mine(path string) []string {
	d.ops.OpenFile(path)
	raw := d.ops.ExtractData()
	records := d.ops.ParseData(raw)
	d.ops.CloseFile(path)
	return records
}

type CSVMinerOps struct{}
func (c *CSVMinerOps) OpenFile(path string) {}
func (c *CSVMinerOps) ExtractData() string { return "id,name\n1,Alpha" }
func (c *CSVMinerOps) ParseData(raw string) []string { return strings.Split(raw, "\n") }
func (c *CSVMinerOps) CloseFile(path string) {}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
from typing import List

class DataMiner(ABC):
    def mine(self, path: str) -> List[str]:
        self._open_file(path)
        raw = self._extract_data()
        records = self._parse_data(raw)
        self._close_file(path)
        return records

    @abstractmethod
    def _open_file(self, path: str) -> None: pass

    @abstractmethod
    def _extract_data(self) -> str: pass

    @abstractmethod
    def _parse_data(self, raw: str) -> List[str]: pass

    def _close_file(self, path: str) -> None: pass

class CSVDataMiner(DataMiner):
    def _open_file(self, path: str) -> None: pass
    def _extract_data(self) -> str: return "row1\nrow2"
    def _parse_data(self, raw: str) -> List[str]: return raw.splitlines()
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub trait DataMinerOps {
    fn open_file(&self, path: &str);
    fn extract_data(&self) -> String;
    fn parse_data(&self, raw: &str) -> Vec<String>;
    fn close_file(&self, path: &str) { let _ = path; }
}

pub struct DataMiner<T: DataMinerOps> {
    ops: T,
}

impl<T: DataMinerOps> DataMiner<T> {
    pub fn new(ops: T) -> Self { Self { ops } }

    pub fn mine(&self, path: &str) -> Vec<String> {
        self.ops.open_file(path);
        let raw = self.ops.extract_data();
        let records = self.ops.parse_data(&raw);
        self.ops.close_file(path);
        records
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/template/TemplateDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/template/TemplateDemo.java)

```java
import java.util.List;

public abstract class DataMiner {
    public final List<String> mine(String path) {
        openFile(path);
        String raw = extractData();
        List<String> records = parseData(raw);
        closeFile(path);
        return records;
    }

    protected abstract void openFile(String path);
    protected abstract String extractData();
    protected abstract List<String> parseData(String raw);
    protected void closeFile(String path) {}
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
abstract class DataMiner {
    fun mine(path: String): List<String> {
        openFile(path)
        val raw = extractData()
        val records = parseData(raw)
        closeFile(path)
        return records
    }

    protected abstract fun openFile(path: String)
    protected abstract fun extractData(): String
    protected abstract fun parseData(raw: String): List<String>
    protected open fun closeFile(path: String) {}
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Template Method](https://refactoring.guru/design-patterns/template-method).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Template Method, p. 325).
