---
id: read-write-lock
title: Read-Write Lock Pattern
sidebar_label: Read-Write Lock
description: Concurrency pattern allowing concurrent read access to a shared resource while requiring exclusive access for write operations.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Read-Write Lock Pattern

The **Read-Write Lock Pattern** (also known as *Shared-Exclusive Lock*) optimizes access to shared resources where reads vastly outnumber writes. It permits multiple reader threads to access data simultaneously, while requiring exclusive access for write operations.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a departure board at a train station. Hundreds of passengers can read the board at the same time without getting in each other's way, because reading does not alter it. When a station clerk needs to update a schedule, however, updates are applied exclusively so no passenger reads a half-written departure time.

Standard mutual exclusion locks (`Mutex`) allow only one thread at a time into a critical section. In read-heavy scenarios (e.g. in-memory caches, configuration registries, catalog lookups), multiple readers accessing shared state concurrently do not cause data races because read operations do not mutate state. Forcing readers to serialize through a single mutex drastically degrades throughput.

The Read-Write Lock pattern solves this by:
- Providing two distinct locking modes: **Shared Read Lock** and **Exclusive Write Lock**.
- Allowing an arbitrary number of readers concurrently if no writer holds the lock.
- Blocking all readers and other writers when a write lock is active.
- Preventing writer starvation through fair scheduling policies.

---

## Structural Diagram

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> ReadLocked : acquireRead() [readers >= 1]
    ReadLocked --> ReadLocked : acquireRead() [readers++]
    ReadLocked --> Unlocked : releaseRead() [readers == 0]
    Unlocked --> WriteLocked : acquireWrite() [exclusive]
    WriteLocked --> Unlocked : releaseWrite()
```

---

## When to Use & When NOT to Use

### When to Use
- When read operations significantly outnumber write operations (e.g. 90%+ reads).
- When read operations take non-trivial time (e.g., searching an in-memory index or traversing a data structure).
- In high-contention multi-threaded environments where standard Mutex creates an execution bottleneck.

### When NOT to Use
- When write operations are frequent or equally balanced with reads (lock management overhead makes it slower than a simple Mutex).
- When critical sections are extremely brief (a few nanoseconds), where spinlocks or atomic operations (`AtomicReference`, CAS) are more efficient.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class AsyncReadWriteLock {
  private readers = 0;
  private writer = false;
  private waitingWriters: Array<() => void> = [];
  private waitingReaders: Array<() => void> = [];

  async acquireRead(): Promise<void> {
    if (this.writer || this.waitingWriters.length > 0) {
      await new Promise<void>((resolve) => this.waitingReaders.push(resolve));
    }
    this.readers++;
  }

  releaseRead(): void {
    this.readers--;
    if (this.readers === 0) this.waitingWriters.shift()?.();
  }

  async acquireWrite(): Promise<void> {
    if (this.writer || this.readers > 0) {
      await new Promise<void>((resolve) => this.waitingWriters.push(resolve));
    }
    this.writer = true;
  }

  releaseWrite(): void {
    this.writer = false;
    if (this.waitingWriters.length > 0) {
      this.waitingWriters.shift()?.();
    } else {
      while (this.waitingReaders.length > 0) this.waitingReaders.shift()?.();
    }
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package concurrency

import "sync"

// In Go, sync.RWMutex provides idiomatic Read-Write Lock support natively
type SharedCache struct {
	mu   sync.RWMutex
	data map[string]string
}

func NewSharedCache() *SharedCache {
	return &SharedCache{data: make(map[string]string)}
}

// Multiple readers can call Get simultaneously
func (c *SharedCache) Get(key string) (string, bool) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	val, ok := c.data[key]
	return val, ok
}

// Only one writer can call Set, locking out all readers and writers
func (c *SharedCache) Set(key, value string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.data[key] = value
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import threading
from typing import Dict, Optional

class SharedCache:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._data: Dict[str, str] = {}

    def get(self, key: str) -> Optional[str]:
        with self._lock:
            return self._data.get(key)

    def set(self, key: str, value: str) -> None:
        with self._lock:
            self._data[key] = value
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;
use std::sync::RwLock;

// Rust std::sync::RwLock provides memory safety across concurrent readers and exclusive writers
pub struct SharedCache {
    data: RwLock<HashMap<String, String>>,
}

impl SharedCache {
    pub fn new() -> Self {
        Self { data: RwLock::new(HashMap::new()) }
    }

    pub fn get(&self, key: &str) -> Option<String> {
        let lock = self.data.read().unwrap();
        lock.get(key).cloned()
    }

    pub fn set(&self, key: &str, value: &str) {
        let mut lock = self.data.write().unwrap();
        lock.insert(key.to_string(), value.to_string());
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.locks.ReentrantReadWriteLock;

public class SharedCache {
    private final Map<String, String> data = new HashMap<>();
    private final ReentrantReadWriteLock rwLock = new ReentrantReadWriteLock();

    public String get(String key) {
        rwLock.readLock().lock();
        try {
            return data.get(key);
        } finally {
            rwLock.readLock().unlock();
        }
    }

    public void set(String key, String value) {
        rwLock.writeLock().lock();
        try {
            data.put(key, value);
        } finally {
            rwLock.writeLock().unlock();
        }
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import java.util.concurrent.locks.ReentrantReadWriteLock
import kotlin.concurrent.read
import kotlin.concurrent.write

class SharedCache {
    private val data = mutableMapOf<String, String>()
    private val lock = ReentrantReadWriteLock()

    fun get(key: String): String? = lock.read { data[key] }

    fun set(key: String, value: String) = lock.write { data[key] = value }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Go Standard Library**: [`sync.RWMutex` — Go Package Docs](https://pkg.go.dev/sync#RWMutex).
- **Rust Standard Library**: [`std::sync::RwLock` — Rust Docs](https://doc.rust-lang.org/std/sync/struct.RwLock.html).
- **Java Documentation**: [`ReentrantReadWriteLock` — Java SE API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html).
- **Java Concurrency**: Brian Goetz et al., *Java Concurrency in Practice* (Chapter 13: Read-Write Locks).
