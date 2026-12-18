---
id: go
title: Go Idiomatic Patterns
sidebar_label: Go
description: "Idiomatic design patterns in Go: Functional Options Pattern and Channel Pipelines."
---

# Go Idiomatic Patterns

The Go programming language favors simplicity, explicit error handling, and composition over deep class hierarchies.
Because Go deliberately lacks constructor overloading, default parameter values, and inheritance,
the community has established idioms that provide clean APIs, safety, and high-throughput concurrency.


## 1. Functional Options Pattern

### Intent & Problem
In Go, structs are typically initialized using constructor functions (e.g., `NewServer(...)`).
As configuration options grow (timeout, port, TLS, rate limits), developers face anti-patterns:
- **Telescoping constructors**: `NewServer`, `NewServerWithTimeout`, `NewServerWithTLS`, etc.
- **Sprawling configuration structs**: Passing `Config{}` exposes unvalidated mutable fields and zero-value ambiguities (e.g. is `0` an intentional timeout or an unset default?).

The **Functional Options Pattern** defines configuration as functions that mutate or validate an unexported struct
pointer.

### Implementation

> Source: [`examples/go/pkg/patterns/idiomatic/options.go`][1]

```go
package idiomatic

type Server struct {
	host       string
	port       int
	timeout    time.Duration
	tlsEnabled bool // ... maxConns, rateLimit
}

type Option func(*Server) error

func WithHost(host string) Option {
	return func(s *Server) error {
		if host = strings.TrimSpace(host); host == "" { return errors.New("empty host") }
		s.host = host
		return nil
	}
}

func WithPort(port int) Option {
	return func(s *Server) error {
		if port < 1 || port > 65535 { return fmt.Errorf("invalid port %d", port) }
		s.port = port
		return nil
	}
}
// ... WithTimeout, WithTLS, etc.

func NewServer(opts ...Option) (*Server, error) {
	srv := &Server{host: "127.0.0.1", port: 8080, timeout: 30 * time.Second}
	for _, opt := range opts {
		if opt != nil { if err := opt(srv); err != nil { return nil, err } }
	}
	return srv, nil
}
```

### Usage

```go
// Clean, self-documenting call site with defaults preserved:
server, err := idiomatic.NewServer(
    idiomatic.WithHost("0.0.0.0"),
    idiomatic.WithPort(9443),
    idiomatic.WithTLS(true),
)
```

### Why Go Provides This Idiom
Go does not have method overloading, default arguments, or optional named parameters.
Functional options allow library authors to extend configuration APIs over time without breaking backward compatibility
or requiring callers to specify irrelevant fields.

### Comparison to GoF Patterns
- **GoF Builder Pattern**: In classic OOP, the Builder pattern requires creating a separate `ServerBuilder` class with setter methods and state storage. Functional Options achieves the same builder benefits in a single constructor function using first-class functions (closures), eliminating builder class proliferation and boilerplate.

### When to Use & When NOT to Use

#### When to Use
- Constructors for structs with multiple optional parameters, timeouts, credentials, or sensible defaults.
- Public library or package APIs where configuration options will expand over time without breaking existing callers.

#### When NOT to Use
- Simple internal structs with 1-2 mandatory fields where standard constructor parameters or struct literals are clearer and simpler.


## 2. Goroutine & Channel Pipelines

### Intent & Problem
Batch processing large data streams sequentially underutilizes multi-core CPUs and causes memory bottlenecks when
holding entire datasets in memory.

In Go, **Pipelines** connect stages of processing via directional channels (`<-chan T`).
Each stage runs in its own goroutine, streaming items asynchronously with backpressure.
For the full Fan-Out / Fan-In stage implementation,
see the [Pipeline Pattern](../patterns/concurrency/pipeline.md) reference.

### Context-Aware Stage Shape

> Source: [`examples/go/pkg/patterns/concurrency/pipeline.go`][2]

```go
func Stage(ctx context.Context, in <-chan int, fn func(int) int) <-chan int {
	out := make(chan int)
	go func() {
		defer close(out)
		for n := range in {
			select {
			case <-ctx.Done():
				return // prevent goroutine leaks on cancellation
			case out <- fn(n):
			}
		}
	}()
	return out
}
```

### Comparison to GoF Patterns
- **GoF Iterator Pattern**: Iterators in OOP require imperative `hasNext()` / `next()` cursor methods and synchronization for concurrent consumption. Go channels natively function as thread-safe iterators over streams (`for val := range ch`).
- **GoF Pipeline / Active Object**: Active Objects serialize requests via thread queues. In Go, channels and `select` statements provide concurrency coordination directly at the language runtime level.

### When to Use & When NOT to Use

#### When to Use
- Multi-stage data processing streams requiring bounded memory and asynchronous backpressure.
- Parallel compute or I/O workloads benefiting from concurrent fan-out and fan-in worker pools.

#### When NOT to Use
- Simple synchronous transformations over small in-memory collections where plain slices and `for` loops have lower overhead and fewer moving parts.


## Further Reading & References

- **Effective Go**: [Concurrency & Channels, Effective Go][3].
- **Functional Options**: Rob Pike, [*Self-referential functions and the design of options*][4], and Dave Cheney, [*Functional options for friendly APIs*][5].
- **Go Blog**: [Go Concurrency Patterns: Pipelines and cancellation][6].

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/idiomatic/options.go
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/concurrency/pipeline.go
[3]: https://go.dev/doc/effective_go#concurrency
[4]: https://commandcenter.blogspot.com/2014/01/self-referential-functions-and-design.html
[5]: https://dave.cheney.net/2014/10/17/functional-options-for-friendly-apis
[6]: https://go.dev/blog/pipelines
