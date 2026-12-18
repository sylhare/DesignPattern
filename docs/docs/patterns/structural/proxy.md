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

### Real-World Analogy

A credit card acts as a proxy for a bank account: merchants accept it wherever cash is expected, while the card network verifies your PIN, checks spending limits, and logs the transaction before touching the underlying funds.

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
export interface DataFetcher { fetchData(query: string): string; }

export class CachingDataFetcherProxy implements DataFetcher {
  private cache = new Map<string, string>();
  constructor(private readonly realFetcher: RealDataFetcher) {}

  fetchData(query: string): string {
    if (this.cache.has(query)) return this.cache.get(query)!;
    const result = this.realFetcher.fetchData(query);
    this.cache.set(query, result);
    return result;
  }
}
// ... RealDataFetcher implementation
```

</TabItem>
<TabItem value="go" label="Go">

```go
type DataFetcher interface { FetchData(query string) string }

type CachingDataFetcherProxy struct {
	realFetcher *RealDataFetcher
	mu          sync.RWMutex
	cache       map[string]string
}

func (c *CachingDataFetcherProxy) FetchData(query string) string {
	// ... RLock check cache; on miss fetch from realFetcher and store under Lock
	return c.realFetcher.FetchData(query)
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from abc import ABC, abstractmethod

class DataFetcher(ABC):
    @abstractmethod
    def fetch_data(self, query: str) -> str: ...

class CachingDataFetcherProxy(DataFetcher):
    def __init__(self, real_fetcher: RealDataFetcher) -> None:
        self._real_fetcher = real_fetcher
        self._cache: dict[str, str] = {}

    def fetch_data(self, query: str) -> str:
        if query not in self._cache:
            self._cache[query] = self._real_fetcher.fetch_data(query)
        return self._cache[query]
# ... RealDataFetcher implementation
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::ops::Deref;
use std::sync::atomic::{AtomicUsize, Ordering};

pub struct LoggingProxy<T> {
    inner: T,
    access_count: AtomicUsize,
}

impl<T> Deref for LoggingProxy<T> {
    type Target = T;
    fn deref(&self) -> &Self::Target {
        self.access_count.fetch_add(1, Ordering::SeqCst);
        &self.inner
    }
}
// ... LoggingProxy::new() and ExpensiveService
```

</TabItem>
<TabItem value="java" label="Java">

```java
public interface DataFetcher { String fetchData(String query); }

public class CachingDataFetcherProxy implements DataFetcher {
    private final RealDataFetcher realFetcher;
    private final Map<String, String> cache = new HashMap<>();

    public CachingDataFetcherProxy(RealDataFetcher realFetcher) { this.realFetcher = realFetcher; }
    public String fetchData(String query) {
        return cache.computeIfAbsent(query, realFetcher::fetchData);
    }
}
// ... RealDataFetcher implementation
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
interface DataFetcher { fun fetchData(query: String): String }

class CachingDataFetcherProxy(
    private val realFetcher: RealDataFetcher,
) : DataFetcher {
    private val cache = mutableMapOf<String, String>()
    override fun fetchData(query: String): String =
        cache.getOrPut(query) { realFetcher.fetchData(query) }
}
// ... RealDataFetcher implementation
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/structural/proxy.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/structural/proxy.ts)
- **Go**: [`go/pkg/patterns/structural/proxy.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/structural/proxy.go)
- **Python**: [`python/src/design_patterns/patterns/structural/proxy.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/structural/proxy.py)
- **Rust**: [`rust/src/patterns/structural/proxy.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/structural/proxy.rs)
- **Java**: [`ProxyDisplay.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/proxy/ProxyDisplay.java), [`ProxyDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/structural/proxy/ProxyDemo.java)

---

## Further Reading & References

- [Refactoring.Guru: Proxy](https://refactoring.guru/design-patterns/proxy)
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 207-217.
- [MDN Web Docs: JavaScript `Proxy`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Proxy)
- [Rust Standard Library: `std::ops::Deref`](https://doc.rust-lang.org/std/ops/trait.Deref.html)
