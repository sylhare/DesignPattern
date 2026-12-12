---
id: intro
title: Introduction
sidebar_label: Introduction
slug: /intro
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Polyglot Design Patterns Hub

Welcome to the **Polyglot Design Patterns Reference Hub** — a production-grade, multi-paradigm catalog implementing software design patterns and architectural blueprints across 7 primary languages and runtimes:

- **TypeScript / React 19**
- **Go 1.23**
- **Python 3.12+**
- **Java 21**
- **Kotlin 2.1**
- **Rust 2021**

---

## Architectural Workflow & Synergies

Modern software engineering rarely uses design patterns in isolation. In real systems, patterns compose into cohesive architectural engines:

```mermaid
graph LR
    Client([Client Request]) --> Controller[API Controller]
    Controller --> Facade[Fulfillment Facade]
    Facade --> Pipeline[Pipeline / Chain of Responsibility]
    Pipeline --> Strategy[Pricing Strategy]
    Pipeline --> Factory[Provider Factory]
    Pipeline --> Observer[Event Dispatcher / Observer]
    Observer --> Kafka[(Event Stream)]
    Observer --> Audit[Audit Logger]
```

---

## Polyglot Pattern Implementations

Below is an example comparing a classic **Singleton / Thread-Safe Instance Provider** across languages:

<Tabs groupId="language">
  <TabItem value="typescript" label="TypeScript" default>

```typescript
export class ConfigurationRegistry {
  private static instance: ConfigurationRegistry | null = null;
  private readonly config: Map<string, string> = new Map();

  private constructor() {}

  public static getInstance(): ConfigurationRegistry {
    if (!ConfigurationRegistry.instance) {
      ConfigurationRegistry.instance = new ConfigurationRegistry();
    }
    return ConfigurationRegistry.instance;
  }

  public get(key: string): string | undefined {
    return this.config.get(key);
  }

  public set(key: string, value: string): void {
    this.config.set(key, value);
  }
}
```

  </TabItem>
  <TabItem value="go" label="Go">

```go
package singleton

import "sync"

type ConfigurationRegistry struct {
	config map[string]string
	mu     sync.RWMutex
}

var (
	instance *ConfigurationRegistry
	once     sync.Once
)

func GetRegistry() *ConfigurationRegistry {
	once.Do(func() {
		instance = &ConfigurationRegistry{
			config: make(map[string]string),
		}
	})
	return instance
}

func (r *ConfigurationRegistry) Get(key string) (string, bool) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	val, ok := r.config[key]
	return val, ok
}
```

  </TabItem>
  <TabItem value="python" label="Python">

```python
from threading import Lock
from typing import Any, Optional


class ConfigurationRegistry:
    _instance: Optional["ConfigurationRegistry"] = None
    _lock: Lock = Lock()

    def __new__(cls) -> "ConfigurationRegistry":
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._config = {}
        return cls._instance

    def get(self, key: str, default: Any = None) -> Any:
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._config[key] = value
```

  </TabItem>
  <TabItem value="java" label="Java">

```java
package com.designpattern.creational.singleton;

import java.util.concurrent.ConcurrentHashMap;

public class ConfigurationRegistry {

    private final ConcurrentHashMap<String, String> config = new ConcurrentHashMap<>();

    private ConfigurationRegistry() {}

    private static final class Holder {
        private static final ConfigurationRegistry INSTANCE = new ConfigurationRegistry();
    }

    public static ConfigurationRegistry getInstance() {
        return Holder.INSTANCE;
    }

    public String get(String key) {
        return config.get(key);
    }

    public void set(String key, String value) {
        config.put(key, value);
    }
}
```

  </TabItem>
  <TabItem value="kotlin" label="Kotlin">

```kotlin
package com.designpattern.creational.singleton

import java.util.concurrent.ConcurrentHashMap

object ConfigurationRegistry {
    private val config = ConcurrentHashMap<String, String>()

    fun get(key: String): String? = config[key]

    fun set(key: String, value: String) {
        config[key] = value
    }
}
```

  </TabItem>
  <TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;
use std::sync::{Arc, OnceLock, RwLock};

#[derive(Default)]
pub struct ConfigurationRegistry {
    config: RwLock<HashMap<String, String>>,
}

impl ConfigurationRegistry {
    pub fn global() -> &'static ConfigurationRegistry {
        static INSTANCE: OnceLock<ConfigurationRegistry> = OnceLock::new();
        INSTANCE.get_or_init(ConfigurationRegistry::default)
    }

    pub fn get(&self, key: &str) -> Option<String> {
        self.config.read().ok()?.get(key).cloned()
    }

    pub fn set(&self, key: String, value: String) {
        if let Ok(mut lock) = self.config.write() {
            lock.insert(key, value);
        }
    }
}
```

  </TabItem>
</Tabs>

---

## Hub Navigation

Navigate the catalog using the sidebar or top navigation:

1. **[Core Principles](/docs/category/core-principles)**: SOLID, Law of Demeter, Code Reduction, and Clean Code fundamentals.
2. **[GoF Patterns](/docs/category/gof-design-patterns)**: Creational, Structural, and Behavioral classic designs.
3. **[Concurrency Patterns](/docs/category/concurrency-patterns)**: Thread pools, workers, reactive pipelines, and mutexes.
4. **[Idiomatic Patterns](/docs/category/idiomatic-language-patterns)**: Language-specific idioms, idiomatic traits, and zero-cost abstractions.
5. **[Pattern Synergies](/docs/category/pattern-synergies)**: High-impact compound pattern architectures.
6. **[Architectural Layouts](/docs/category/architectural-layouts)**: Hexagonal / Clean Architecture, MVC, and Domain-Driven Design.
7. **[AI Design Advisor](/docs/category/ai-design-advisor)**: Interactive matrix for pattern selection and anti-pattern avoidance.
