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
  private settings: Map<string, string> = new Map();

  private constructor() {}

  public static getInstance(): AppConfig {
    if (!AppConfig.instance) {
      AppConfig.instance = new AppConfig();
    }
    return AppConfig.instance;
  }

  public get(key: string): string | undefined {
    return this.settings.get(key);
  }

  public set(key: string, value: string): void {
    this.settings.set(key, value);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import "sync"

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

func (c *AppConfig) Get(key string) (string, bool) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	val, ok := c.settings[key]
	return val, ok
}

func (c *AppConfig) Set(key, value string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.settings[key] = value
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import threading
from typing import Any, Optional

class AppConfig:
    _instance: Optional["AppConfig"] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "AppConfig":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._settings = {}
                    cls._instance = instance
        return cls._instance

    def get(self, key: str, default: Optional[Any] = None) -> Optional[Any]:
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings[key] = value
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;
use std::sync::{OnceLock, RwLock};

pub struct AppConfig {
    settings: RwLock<HashMap<String, String>>,
}

static INSTANCE: OnceLock<AppConfig> = OnceLock::new();

impl AppConfig {
    pub fn instance() -> &'static AppConfig {
        INSTANCE.get_or_init(|| AppConfig {
            settings: RwLock::new(HashMap::new()),
        })
    }

    pub fn get(&self, key: &str) -> Option<String> {
        self.settings.read().unwrap().get(key).cloned()
    }

    pub fn set(&self, key: impl Into<String>, value: impl Into<String>) {
        self.settings.write().unwrap().insert(key.into(), value.into());
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.concurrent.ConcurrentHashMap;
import java.util.Map;

public final class AppConfig {
    private static volatile AppConfig instance;
    private final Map<String, String> settings = new ConcurrentHashMap<>();

    private AppConfig() {}

    public static AppConfig getInstance() {
        if (instance == null) {
            synchronized (AppConfig.class) {
                if (instance == null) {
                    instance = new AppConfig();
                }
            }
        }
        return instance;
    }

    public String get(String key) { return settings.get(key); }
    public void set(String key, String value) { settings.put(key, value); }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
// In Kotlin, the `object` declaration provides a thread-safe Singleton natively
object AppConfig {
    private val settings = mutableMapOf<String, String>()

    @Synchronized
    fun get(key: String): String? = settings[key]

    @Synchronized
    fun set(key: String, value: String) { settings[key] = value }
}
```

</TabItem>
</Tabs>
