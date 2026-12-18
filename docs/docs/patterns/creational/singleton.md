---
id: singleton
title: Singleton Pattern
sidebar_label: Singleton
description: Creational pattern ensuring a class has only one instance while providing a global access point to it.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Singleton Pattern

The **Singleton Pattern** is a creational design pattern that guarantees that a class has only one instance while providing a global point of access to that instance.

---

## Problem Solved & Intent

### Real-World Analogy

An air traffic control tower for a given airport is a singleton: every pilot landing or taking off coordinates with the exact same tower. Spinning up a second independent tower for the same runway would create conflicting instructions and collisions.

Certain shared resources across an application (such as connection pools, hardware drivers, or global configuration stores) must maintain a single authoritative state. Creating multiple instances can lead to data races, resource exhaustion, or inconsistent behavior.

The Singleton pattern solves this by:
- Making the default constructor private to prevent direct instantiation.
- Storing the unique instance in a private static field.
- Providing a static access method (`getInstance`) with thread-safe initialization.

---

## Structural Diagram

```mermaid
classDiagram
    class AppConfig {
        -instance: AppConfig$
        -settings: Map
        -AppConfig()
        +getInstance()$ AppConfig
        +get(key: string) string
        +set(key: string, val: string) void
    }
```

---

## When to Use & When NOT to Use

### When to Use
- When exactly one instance of a class is needed to coordinate actions across the system.
- When strict control over global state or shared hardware/resource access is mandatory.
- When lazy initialization is preferred to defer costly resource allocation until first use.

### When NOT to Use
- In unit-test-heavy codebases where singletons introduce hidden dependencies and shared mutable state between tests (prefer Dependency Injection).
- When multithreaded contention on the singleton creates concurrency bottlenecks.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class AppConfig {
  private static instance: AppConfig | null = null;
  private settings = new Map<string, string>();

  private constructor() {}

  public static getInstance(): AppConfig {
    if (!AppConfig.instance) AppConfig.instance = new AppConfig();
    return AppConfig.instance;
  }
  // ... get(key), set(key, value)
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type AppConfig struct {
	mu       sync.RWMutex
	settings map[string]string
}

var (
	configInstance *AppConfig
	configOnce     sync.Once
)

func GetConfigInstance() *AppConfig {
	configOnce.Do(func() {
		configInstance = &AppConfig{settings: make(map[string]string)}
	})
	return configInstance
}
// ... synchronized Get(key) and Set(key, value) methods
```

</TabItem>
<TabItem value="python" label="Python">

```python
import threading

class AppConfig:
    _instance: "AppConfig | None" = None
    _lock = threading.Lock()

    def __new__(cls) -> "AppConfig":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._settings = {}
        return cls._instance
    # ... get(key), set(key, value)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::sync::{OnceLock, RwLock};

pub struct AppConfig {
    settings: RwLock<HashMap<String, String>>,
}

static INSTANCE: OnceLock<AppConfig> = OnceLock::new();

impl AppConfig {
    pub fn instance() -> &'static AppConfig {
        INSTANCE.get_or_init(|| AppConfig { settings: RwLock::new(HashMap::new()) })
    }
    // ... get(&self, key), set(&self, key, value)
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public final class AppConfig {
    private static volatile AppConfig instance;
    private final Map<String, String> settings = new ConcurrentHashMap<>();

    private AppConfig() {}

    public static AppConfig getInstance() {
        if (instance == null) {
            synchronized (AppConfig.class) {
                if (instance == null) instance = new AppConfig();
            }
        }
        return instance;
    }
    // ... get(key), set(key, value)
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
object AppConfig {
    private val settings = mutableMapOf<String, String>()

    @Synchronized
    fun get(key: String): String? = settings[key]
    // ... @Synchronized set(key, value)
}
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/creational/singleton.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/creational/singleton.ts)
- **Go**: [`go/pkg/patterns/creational/singleton.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/creational/singleton.go)
- **Python**: [`python/src/design_patterns/patterns/creational/singleton.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/creational/singleton.py)
- **Rust**: [`rust/src/patterns/creational/singleton.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/creational/singleton.rs)
- **Java**: [`Singleton.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/singleton/Singleton.java), [`SingletonDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/singleton/SingletonDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Singleton](https://refactoring.guru/design-patterns/singleton)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 127-134.
- Bloch, Joshua (2018), *Effective Java* (3rd ed.), Item 3: "Enforce the singleton property with a private constructor or an enum type".
- [Go Standard Library: `sync.Once`](https://pkg.go.dev/sync#Once)
- [Rust Standard Library: `std::sync::OnceLock`](https://doc.rust-lang.org/std/sync/struct.OnceLock.html)
