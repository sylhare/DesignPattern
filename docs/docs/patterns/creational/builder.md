---
id: builder
title: Builder Pattern
sidebar_label: Builder
description: Creational pattern separating the construction of a complex object from its representation.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Builder Pattern

The **Builder Pattern** is a creational design pattern that allows constructing complex objects step-by-step. It enables producing different types and representations of an object using the same construction code while enforcing domain invariants.

---

## Problem Solved & Intent

### Real-World Analogy

Ordering a custom sandwich at a deli counter follows the builder pattern: you start with bread, optionally add cheese, vegetables, and sauce in any order, and skip what you do not want. Only when you say "that's it" does the counter staff wrap and hand over the finished sandwich.

Telescoping constructors with numerous optional parameters lead to anti-patterns, confusing parameter order, and hard-to-maintain calls (e.g. `new HttpRequest("url", "GET", null, null, 5000, true)`).

The Builder pattern solves this by:
- Encapsulating construction logic in a dedicated builder class.
- Providing a fluent, readable API with clear setter methods.
- Validating business constraints and invariants in `build()` before returning an immutable product.

---

## Structural Diagram

```mermaid
classDiagram
    class HttpRequest {
        +url: string
        +method: string
        +headers: Map
        +body: string
        +timeout: number
    }

    class HttpRequestBuilder {
        -url: string
        -method: string
        -headers: Map
        -body: string
        -timeout: number
        +setUrl(url) HttpRequestBuilder
        +setMethod(method) HttpRequestBuilder
        +addHeader(key, val) HttpRequestBuilder
        +setBody(body) HttpRequestBuilder
        +setTimeout(timeout) HttpRequestBuilder
        +build() HttpRequest
    }

    HttpRequestBuilder ..> HttpRequest : builds
```

---

## When to Use & When NOT to Use

### When to Use
- When constructing objects with many optional configuration parameters.
- When object initialization requires validation of inter-parameter dependencies before instantiation.
- When creating immutable domain objects (`frozen` / `readonly`).

### When NOT to Use
- When the object is simple with 1-2 parameters.
- In languages that support named parameters and default arguments natively (e.g., Python / Kotlin) for simple data transfer objects, unless complex multi-step validation is necessary.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface HttpRequest {
  url: string;
  method: string;
  headers: Record<string, string>;
  // ... optional body, timeout
}

export class HttpRequestBuilder {
  private url?: string;
  private method = 'GET';
  private headers: Record<string, string> = {};

  setUrl(url: string): this { this.url = url; return this; }
  setMethod(method: 'GET' | 'POST' | 'PUT' | 'DELETE'): this { this.method = method; return this; }
  addHeader(k: string, v: string): this { this.headers[k] = v; return this; }
  // ... setBody, setTimeout

  build(): HttpRequest {
    if (!this.url) throw new Error('URL is required');
    return { url: this.url, method: this.method, headers: { ...this.headers } };
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
type HTTPRequest struct {
	URL     string
	Method  string
	Headers map[string]string
	// ... Body, Timeout
}

type HTTPRequestBuilder struct {
	url, method string
	headers     map[string]string
}

func NewHTTPRequestBuilder() *HTTPRequestBuilder {
	return &HTTPRequestBuilder{method: "GET", headers: make(map[string]string)}
}

func (b *HTTPRequestBuilder) SetURL(u string) *HTTPRequestBuilder      { b.url = u; return b }
func (b *HTTPRequestBuilder) AddHeader(k, v string) *HTTPRequestBuilder { b.headers[k] = v; return b }
// ... SetMethod, SetTimeout

func (b *HTTPRequestBuilder) Build() (*HTTPRequest, error) {
	if b.url == "" { return nil, errors.New("url required") }
	return &HTTPRequest{URL: b.url, Method: b.method, Headers: b.headers}, nil
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
@dataclass(frozen=True)
class HttpRequest:
    url: str
    method: str = "GET"
    headers: dict[str, str] = field(default_factory=dict)
    # ... body, timeout

class HttpRequestBuilder:
    def __init__(self) -> None:
        self._url: str | None = None
        self._method = "GET"
        self._headers: dict[str, str] = {}

    def set_url(self, url: str) -> "HttpRequestBuilder": self._url = url; return self
    def add_header(self, k: str, v: str) -> "HttpRequestBuilder": self._headers[k] = v; return self
    # ... set_method, set_body, set_timeout

    def build(self) -> HttpRequest:
        if not self._url: raise ValueError("URL is required")
        return HttpRequest(url=self._url, method=self._method, headers=dict(self._headers))
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct HttpRequest {
    pub url: String,
    pub method: String,
    pub headers: HashMap<String, String>,
    // ... timeout_ms
}

#[derive(Default)]
pub struct HttpRequestBuilder {
    url: Option<String>,
    method: Option<String>,
    headers: HashMap<String, String>,
}

impl HttpRequestBuilder {
    pub fn url(mut self, url: impl Into<String>) -> Self { self.url = Some(url.into()); self }
    pub fn header(mut self, k: impl Into<String>, v: impl Into<String>) -> Self {
        self.headers.insert(k.into(), v.into()); self
    }
    // ... method, timeout_ms

    pub fn build(self) -> Result<HttpRequest, &'static str> {
        let url = self.url.ok_or("URL required")?;
        Ok(HttpRequest { url, method: self.method.unwrap_or_else(|| "GET".into()), headers: self.headers })
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
public final class HttpRequest {
    private final String url, method;
    private final Map<String, String> headers;
    private HttpRequest(Builder b) { /* ... copy fields immutably */ }

    public static class Builder {
        private String url, method = "GET";
        private final Map<String, String> headers = new HashMap<>();

        public Builder url(String url) { this.url = url; return this; }
        public Builder header(String k, String v) { this.headers.put(k, v); return this; }
        // ... method, timeout

        public HttpRequest build() {
            if (url == null) throw new IllegalStateException("URL required");
            return new HttpRequest(this);
        }
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
data class HttpRequest(
    val url: String,
    val method: String = "GET",
    val headers: Map<String, String> = emptyMap(),
) {
    class Builder {
        private var url: String? = null
        private val headers = mutableMapOf<String, String>()

        fun url(url: String) = apply { this.url = url }
        fun header(k: String, v: String) = apply { headers[k] = v }
        // ... method, timeout

        fun build(): HttpRequest = HttpRequest(
            url = url ?: error("URL is required"),
            headers = headers.toMap(),
        )
    }
}
```

</TabItem>
</Tabs>

### Full Runnable Code

- **TypeScript**: [`typescript/src/patterns/creational/builder.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/creational/builder.ts)
- **Go**: [`go/pkg/patterns/creational/builder.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/creational/builder.go)
- **Python**: [`python/src/design_patterns/patterns/creational/builder.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/creational/builder.py)
- **Rust**: [`rust/src/patterns/creational/builder.rs`](https://github.com/sylhare/DesignPattern/blob/master/rust/src/patterns/creational/builder.rs)
- **Java**: [`ToyBuilder.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/creational/builder/ToyBuilder.java), [`OrderBuilder.java`](https://github.com/sylhare/DesignPattern/blob/master/java/src/main/java/com/designpattern/synergies/order_fulfillment/OrderBuilder.java)
- **Kotlin**: [`DslBuilder.kt`](https://github.com/sylhare/DesignPattern/blob/master/kotlin/src/main/kotlin/com/designpattern/patterns/idiomatic/DslBuilder.kt)

---

## Further Reading & References

- [Refactoring.Guru: Builder](https://refactoring.guru/design-patterns/builder)
- Bloch, Joshua (2018), *Effective Java* (3rd ed.), Item 2: "Consider a builder when faced with many constructor parameters".
- Gamma, Helm, Johnson, Vlissides (1994), *Design Patterns*, pp. 97-106.
- [Rust Unofficial Patterns: Builder](https://rust-unofficial.github.io/patterns/patterns/creational/builder.html)
