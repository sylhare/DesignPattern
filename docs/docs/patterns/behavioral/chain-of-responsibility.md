---
id: chain-of-responsibility
title: Chain of Responsibility Pattern
sidebar_label: Chain of Responsibility
description: Behavioral pattern passing requests along a chain of handlers until one handles it.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Chain of Responsibility Pattern

The **Chain of Responsibility Pattern** is a behavioral design pattern that lets you pass requests along a chain of handlers. Upon receiving a request, each handler decides either to process the request or to pass it to the next handler in the chain.

---

## Problem Solved & Intent

### Real-World Analogy

Think of calling customer support. An automated menu handles simple balance checks, a tier-1 agent handles routine refunds, and an escalation specialist handles complex billing disputes. Each station either resolves your request on the spot or forwards it to the next level in line.

Monolithic request-processing pipelines (such as HTTP middleware, authentication checks, authorization verification, data validation, and rate limiting) often devolve into deeply nested `if-else` blocks inside a single controller or handler. Adding, removing, or reordering checks requires modifying fragile monolithic methods.

The Chain of Responsibility solves this by:
- Decoupling senders of a request from its receivers.
- Giving multiple objects a chance to handle the request or perform pipeline actions.
- Allowing handlers to be added, removed, or reordered dynamically at runtime.

---

## Structural Diagram

```mermaid
classDiagram
    class RequestHandler {
        <<interface>>
        +setNext(handler: RequestHandler) RequestHandler
        +handle(request: HttpRequestContext) string
    }

    class BaseRequestHandler {
        -nextHandler: RequestHandler
        +setNext(handler: RequestHandler) RequestHandler
        +handle(request: HttpRequestContext) string
    }

    class AuthenticationHandler {
        +handle(request: HttpRequestContext) string
    }

    class RateLimitHandler {
        -maxRequests: int
        +handle(request: HttpRequestContext) string
    }

    class PayloadValidationHandler {
        +handle(request: HttpRequestContext) string
    }

    RequestHandler <|.. BaseRequestHandler
    BaseRequestHandler <|-- AuthenticationHandler
    BaseRequestHandler <|-- RateLimitHandler
    BaseRequestHandler <|-- PayloadValidationHandler
    BaseRequestHandler o--> RequestHandler : next
```

---

## When to Use & When NOT to Use

### When to Use
- When your program needs to process a variety of requests in several ways, but the exact types of requests and their sequences are unknown beforehand.
- When it is essential to execute several handlers in a strict, configurable sequence (e.g., HTTP middleware chains, event filtering).
- When the set of handlers and their order must change dynamically at runtime.

### When NOT to Use
- When every request must always be handled by exactly one predictable receiver (use direct dispatch or Strategy).
- When deep chains cause unobservable dropped requests if no handler accepts the input.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`typescript/src/patterns/behavioral/chain-of-responsibility.ts`](https://github.com/sylhare/DesignPattern/blob/master/typescript/src/patterns/behavioral/chain-of-responsibility.ts)

```typescript
export interface HttpRequestContext {
  token?: string;
  requestCount: number;
  body?: string;
}

export interface RequestHandler {
  setNext(handler: RequestHandler): RequestHandler;
  handle(request: HttpRequestContext): string;
}

export abstract class BaseRequestHandler implements RequestHandler {
  private nextHandler: RequestHandler | null = null;

  setNext(handler: RequestHandler): RequestHandler {
    this.nextHandler = handler;
    return handler;
  }

  handle(request: HttpRequestContext): string {
    if (this.nextHandler) return this.nextHandler.handle(request);
    return 'OK: Request processed successfully';
  }
}

export class AuthenticationHandler extends BaseRequestHandler {
  handle(request: HttpRequestContext): string {
    if (request.token !== 'valid-token') return 'FAIL: Unauthorized';
    return super.handle(request);
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`go/pkg/patterns/behavioral/chain_of_responsibility.go`](https://github.com/sylhare/DesignPattern/blob/master/go/pkg/patterns/behavioral/chain_of_responsibility.go)

```go
package patterns

type HTTPRequestContext struct {
	Token        string
	RequestCount int
	Body         string
}

type RequestHandler interface {
	SetNext(handler RequestHandler) RequestHandler
	Handle(req *HTTPRequestContext) string
}

type BaseRequestHandler struct{ next RequestHandler }

func (b *BaseRequestHandler) SetNext(h RequestHandler) RequestHandler {
	b.next = h
	return h
}

func (b *BaseRequestHandler) Handle(req *HTTPRequestContext) string {
	if b.next != nil { return b.next.Handle(req) }
	return "OK: Request processed successfully"
}

type AuthenticationHandler struct{ BaseRequestHandler }

func (a *AuthenticationHandler) Handle(req *HTTPRequestContext) string {
	if req.Token != "valid-token" { return "FAIL: Unauthorized" }
	return a.BaseRequestHandler.Handle(req)
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`python/src/design_patterns/patterns/behavioral/chain_of_responsibility.py`](https://github.com/sylhare/DesignPattern/blob/master/python/src/design_patterns/patterns/behavioral/chain_of_responsibility.py)

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

@dataclass
class HttpRequestContext:
    request_count: int = 0
    token: Optional[str] = None
    body: Optional[str] = None

class RequestHandler(ABC):
    @abstractmethod
    def set_next(self, handler: "RequestHandler") -> "RequestHandler": pass
    @abstractmethod
    def handle(self, request: HttpRequestContext) -> str: pass

class BaseRequestHandler(RequestHandler):
    def __init__(self) -> None:
        self._next: Optional[RequestHandler] = None

    def set_next(self, handler: RequestHandler) -> RequestHandler:
        self._next = handler
        return handler

    def handle(self, request: HttpRequestContext) -> str:
        if self._next: return self._next.handle(request)
        return "OK: Request processed successfully"

class AuthenticationHandler(BaseRequestHandler):
    def handle(self, request: HttpRequestContext) -> str:
        if request.token != "valid-token": return "FAIL: Unauthorized"
        return super().handle(request)
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
pub struct HttpRequestContext {
    pub token: Option<String>,
    pub request_count: usize,
}

pub trait RequestHandler {
    fn handle(&self, ctx: &HttpRequestContext) -> Result<(), &'static str>;
}

pub struct AuthHandler {
    pub next: Option<Box<dyn RequestHandler>>,
}

impl RequestHandler for AuthHandler {
    fn handle(&self, ctx: &HttpRequestContext) -> Result<(), &'static str> {
        if ctx.token.as_deref() != Some("valid-token") {
            return Err("FAIL: Unauthorized");
        }
        if let Some(ref next) = self.next {
            next.handle(ctx)
        } else {
            Ok(())
        }
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

> Classic Java demo: [`Pattern/src/pattern/behavioral/chain/ChainDemo.java`](https://github.com/sylhare/DesignPattern/blob/master/Pattern/src/pattern/behavioral/chain/ChainDemo.java)

```java
public abstract class RequestHandler {
    private RequestHandler next;

    public RequestHandler setNext(RequestHandler next) {
        this.next = next;
        return next;
    }

    public String handle(String token, String body) {
        if (next != null) return next.handle(token, body);
        return "OK: Success";
    }
}

public class AuthenticationHandler extends RequestHandler {
    @Override
    public String handle(String token, String body) {
        if (!"valid-token".equals(token)) return "FAIL: Unauthorized";
        return super.handle(token, body);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
data class RequestContext(val token: String?, val body: String?)

abstract class RequestHandler {
    private var next: RequestHandler? = null

    fun setNext(handler: RequestHandler): RequestHandler {
        this.next = handler
        return handler
    }

    open fun handle(ctx: RequestContext): String {
        return next?.handle(ctx) ?: "OK: Success"
    }
}

class AuthHandler : RequestHandler() {
    override fun handle(ctx: RequestContext): String {
        if (ctx.token != "valid-token") return "FAIL: Unauthorized"
        return super.handle(ctx)
    }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Refactoring.Guru**: [Chain of Responsibility](https://refactoring.guru/design-patterns/chain-of-responsibility).
- **Gang of Four (GoF)**: Erich Gamma et al., *Design Patterns: Elements of Reusable Object-Oriented Software* (Chain of Responsibility, p. 223).
