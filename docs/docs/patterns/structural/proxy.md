---
id: proxy
title: Proxy Pattern
sidebar_label: Proxy
description: Structural pattern providing a surrogate or placeholder for another object to control access to it.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Proxy Pattern

The **Proxy Pattern** is a structural design pattern that lets you provide a substitute or placeholder for another object. A proxy controls access to the original object, allowing you to perform something either before or after the request gets through to the original object.

---

## Problem Solved & Intent

Accessing certain services or heavyweight resources directly (such as remote network APIs, expensive database queries, or large disk files) introduces performance degradation or security vulnerabilities if callers make repeated redundant calls or bypass permission checks.

The Proxy pattern solves this by:
- Presenting the same interface as the underlying real subject.
- Intercepting calls to manage cross-cutting concerns:
  - **Caching Proxy**: Caches expensive operation results.
  - **Protection Proxy**: Checks authentication/authorization before delegating.
  - **Virtual Proxy / Lazy Loading**: Defers creating heavyweight objects until first access.
  - **Smart Reference / Logging Proxy**: Counts references or logs accesses (e.g. via `Deref` in Rust).

---

## Structural Diagram

```mermaid
classDiagram
    class DataFetcher {
        <<interface>>
        +fetchData(query: string) string
    }

    class RealDataFetcher {
        +callCount: int
        +fetchData(query: string) string
    }

    class CachingDataFetcherProxy {
        -realFetcher: RealDataFetcher
        -cache: Map
        +fetchData(query: string) string
        +getCacheSize() int
    }

    DataFetcher <|.. RealDataFetcher
    DataFetcher <|.. CachingDataFetcherProxy
    CachingDataFetcherProxy o--> RealDataFetcher : delegates on cache miss
```

---

## When to Use & When NOT to Use

### When to Use
- **Lazy loading (virtual proxy)**: When you have a heavyweight service object that wastes system resources by being always up.
- **Access control (protection proxy)**: When you want only specific clients to be able to use the service object.
- **Caching results (caching proxy)**: When you need to cache results of client requests and manage the lifecycle of this cache.
- **Smart reference / audit logging**: When you need to track or audit interactions with an underlying object.

### When NOT to Use
- When introducing a proxy adds needless latency to lightweight, direct operations.
- When the proxy interface drifts out of sync with the underlying service.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface DataFetcher {
  fetchData(query: string): string;
}

export class RealDataFetcher implements DataFetcher {
  public callCount: number = 0;

  fetchData(query: string): string {
    this.callCount++;
    return `result_for_${query}`;
  }
}

export class CachingDataFetcherProxy implements DataFetcher {
  private cache: Map<string, string> = new Map();

  constructor(private readonly realFetcher: RealDataFetcher) {}

  fetchData(query: string): string {
    if (this.cache.has(query)) {
      return this.cache.get(query)!;
    }
    const result = this.realFetcher.fetchData(query);
    this.cache.set(query, result);
    return result;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import (
	"fmt"
	"sync"
)

type DataFetcher interface {
	FetchData(query string) string
}

type RealDataFetcher struct {
	mu        sync.Mutex
	CallCount int
}

func (r *RealDataFetcher) FetchData(query string) string {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.CallCount++
	return fmt.Sprintf("result_for_%s", query)
}

type CachingDataFetcherProxy struct {
	realFetcher *RealDataFetcher
	mu          sync.RWMutex
	cache       map[string]string
}

func NewCachingDataFetcherProxy(realFetcher *RealDataFetcher) *CachingDataFetcherProxy {
	return &CachingDataFetcherProxy{
		realFetcher: realFetcher,
		cache:       make(map[string]string),
	}
}

func (c *CachingDataFetcherProxy) FetchData(query string) string {
	c.mu.RLock()
	val, ok := c.cache[query]
	c.mu.RUnlock()
	if ok {
		return val
	}

	res := c.realFetcher.FetchData(query)
	c.mu.Lock()
	c.cache[query] = res
	c.mu.Unlock()
	return res
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod
from typing import Dict

class DataFetcher(ABC):
    @abstractmethod
    def fetch_data(self, query: str) -> str: pass

class RealDataFetcher(DataFetcher):
    def __init__(self) -> None:
        self.call_count: int = 0

    def fetch_data(self, query: str) -> str:
        self.call_count += 1
        return f"result_for_{query}"

class CachingDataFetcherProxy(DataFetcher):
    def __init__(self, real_fetcher: RealDataFetcher) -> None:
        self._real_fetcher = real_fetcher
        self._cache: Dict[str, str] = {}

    def fetch_data(self, query: str) -> str:
        if query in self._cache:
            return self._cache[query]
        res = self._real_fetcher.fetch_data(query)
        self._cache[query] = res
        return res
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::ops::Deref;
use std::sync::atomic::{AtomicUsize, Ordering};

pub struct ExpensiveService {
    pub name: String,
}

impl ExpensiveService {
    pub fn new(name: impl Into<String>) -> Self { Self { name: name.into() } }
    pub fn execute(&self) -> String { format!("Executed by {}", self.name) }
}

// In Rust, implementing Deref provides transparent smart-pointer proxying
pub struct LoggingProxy<T> {
    inner: T,
    access_count: AtomicUsize,
}

impl<T> LoggingProxy<T> {
    pub fn new(inner: T) -> Self {
        Self { inner, access_count: AtomicUsize::new(0) }
    }
    pub fn access_count(&self) -> usize {
        self.access_count.load(Ordering::SeqCst)
    }
}

impl<T> Deref for LoggingProxy<T> {
    type Target = T;
    fn deref(&self) -> &Self::Target {
        self.access_count.fetch_add(1, Ordering::SeqCst);
        &self.inner
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.HashMap;
import java.util.Map;

public interface DataFetcher {
    String fetchData(String query);
}

public class RealDataFetcher implements DataFetcher {
    private int callCount = 0;
    public String fetchData(String query) {
        callCount++;
        return "result_for_" + query;
    }
}

public class CachingDataFetcherProxy implements DataFetcher {
    private final RealDataFetcher realFetcher;
    private final Map<String, String> cache = new HashMap<>();

    public CachingDataFetcherProxy(RealDataFetcher realFetcher) {
        this.realFetcher = realFetcher;
    }

    public String fetchData(String query) {
        return cache.computeIfAbsent(query, realFetcher::fetchData);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface DataFetcher {
    fun fetchData(query: String): String
}

class RealDataFetcher : DataFetcher {
    var callCount = 0
    override fun fetchData(query: String): String {
        callCount++
        return "result_for_$query"
    }
}

class CachingDataFetcherProxy(
    private val realFetcher: RealDataFetcher
) : DataFetcher {
    private val cache = mutableMapOf<String, String>()

    override fun fetchData(query: String): String =
        cache.getOrPut(query) { realFetcher.fetchData(query) }
}
```

</TabItem>
</Tabs>
