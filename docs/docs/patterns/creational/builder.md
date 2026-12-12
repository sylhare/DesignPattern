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
- When the object is simple with 1–2 parameters.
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
  body?: string;
  timeout: number;
}

export class HttpRequestBuilder {
  private url?: string;
  private method: string = 'GET';
  private headers: Record<string, string> = {};
  private body?: string;
  private timeout: number = 5000;

  setUrl(url: string): this { this.url = url; return this; }
  setMethod(method: 'GET' | 'POST' | 'PUT' | 'DELETE'): this { this.method = method; return this; }
  addHeader(key: string, value: string): this { this.headers[key] = value; return this; }
  setBody(body: string): this { this.body = body; return this; }
  setTimeout(timeout: number): this { this.timeout = timeout; return this; }

  build(): HttpRequest {
    if (!this.url) throw new Error('URL is required');
    return { url: this.url, method: this.method, headers: { ...this.headers }, body: this.body, timeout: this.timeout };
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package patterns

import (
	"errors"
	"time"
)

type HTTPRequest struct {
	URL     string
	Method  string
	Headers map[string]string
	Timeout time.Duration
}

type HTTPRequestBuilder struct {
	url     string
	method  string
	headers map[string]string
	timeout time.Duration
}

func NewHTTPRequestBuilder() *HTTPRequestBuilder {
	return &HTTPRequestBuilder{method: "GET", headers: make(map[string]string), timeout: 5 * time.Second}
}

func (b *HTTPRequestBuilder) SetURL(url string) *HTTPRequestBuilder { b.url = url; return b }
func (b *HTTPRequestBuilder) SetMethod(method string) *HTTPRequestBuilder { b.method = method; return b }
func (b *HTTPRequestBuilder) AddHeader(k, v string) *HTTPRequestBuilder { b.headers[k] = v; return b }
func (b *HTTPRequestBuilder) Build() (*HTTPRequest, error) {
	if b.url == "" { return nil, errors.New("url required") }
	return &HTTPRequest{URL: b.url, Method: b.method, Headers: b.headers, Timeout: b.timeout}, nil
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from dataclasses import dataclass, field
from typing import Optional, Dict

@dataclass(frozen=True)
class HttpRequest:
    url: str
    method: str = "GET"
    headers: Dict[str, str] = field(default_factory=dict)
    body: Optional[str] = None
    timeout: float = 5.0

class HttpRequestBuilder:
    def __init__(self) -> None:
        self._url: Optional[str] = None
        self._method: str = "GET"
        self._headers: Dict[str, str] = {}
        self._body: Optional[str] = None
        self._timeout: float = 5.0

    def set_url(self, url: str) -> "HttpRequestBuilder": self._url = url; return self
    def set_method(self, method: str) -> "HttpRequestBuilder": self._method = method.upper(); return self
    def add_header(self, k: str, v: str) -> "HttpRequestBuilder": self._headers[k] = v; return self
    def set_body(self, b: str) -> "HttpRequestBuilder": self._body = b; return self
    def build(self) -> HttpRequest:
        if not self._url: raise ValueError("URL is required")
        return HttpRequest(url=self._url, method=self._method, headers=dict(self._headers), body=self._body, timeout=self._timeout)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::collections::HashMap;

pub struct HttpRequest {
    pub url: String,
    pub method: String,
    pub headers: HashMap<String, String>,
    pub timeout_ms: u64,
}

#[derive(Default)]
pub struct HttpRequestBuilder {
    url: Option<String>,
    method: Option<String>,
    headers: HashMap<String, String>,
    timeout_ms: Option<u64>,
}

impl HttpRequestBuilder {
    pub fn new() -> Self { Self::default() }
    pub fn url(mut self, url: impl Into<String>) -> Self { self.url = Some(url.into()); self }
    pub fn method(mut self, method: impl Into<String>) -> Self { self.method = Some(method.into()); self }
    pub fn header(mut self, k: impl Into<String>, v: impl Into<String>) -> Self { self.headers.insert(k.into(), v.into()); self }
    pub fn build(self) -> Result<HttpRequest, &'static str> {
        let url = self.url.ok_or("URL required")?;
        Ok(HttpRequest { url, method: self.method.unwrap_or_else(|| "GET".into()), headers: self.headers, timeout_ms: self.timeout_ms.unwrap_or(5000) })
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.HashMap;
import java.util.Map;

public final class HttpRequest {
    private final String url;
    private final String method;
    private final Map<String, String> headers;

    private HttpRequest(Builder b) {
        this.url = b.url;
        this.method = b.method;
        this.headers = Map.copyOf(b.headers);
    }

    public static class Builder {
        private String url;
        private String method = "GET";
        private final Map<String, String> headers = new HashMap<>();

        public Builder url(String url) { this.url = url; return this; }
        public Builder method(String method) { this.method = method; return this; }
        public Builder header(String k, String v) { this.headers.put(k, v); return this; }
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
    val timeoutMs: Long = 5000L
) {
    class Builder {
        private var url: String? = null
        private var method: String = "GET"
        private val headers = mutableMapOf<String, String>()

        fun url(url: String) = apply { this.url = url }
        fun method(method: String) = apply { this.method = method }
        fun header(key: String, value: String) = apply { headers[key] = value }
        fun build(): HttpRequest {
            val u = url ?: error("URL is required")
            return HttpRequest(url = u, method = method, headers = headers.toMap())
        }
    }
}
```

</TabItem>
</Tabs>
