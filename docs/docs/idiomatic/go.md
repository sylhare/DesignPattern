---
id: go
title: Go Idiomatic Patterns
sidebar_label: Go
description: "Idiomatic design patterns in Go: Functional Options Pattern and Channel Pipelines."
---

# Go Idiomatic Patterns

The Go programming language favors simplicity, explicit error handling, and composition over deep class hierarchies. Because Go deliberately lacks constructor overloading, default parameter values, and inheritance, the community has established idioms that provide clean APIs, safety, and high-throughput concurrency.

---

## 1. Functional Options Pattern

### Intent & Problem
In Go, structs are typically initialized using constructor functions (e.g., `NewServer(...)`). As configuration options grow (timeout, port, TLS, rate limits), developers face anti-patterns:
- **Telescoping constructors**: `NewServer`, `NewServerWithTimeout`, `NewServerWithTLS`, etc.
- **Sprawling configuration structs**: Passing `Config{}` exposes unvalidated mutable fields and zero-value ambiguities (e.g. is `0` an intentional timeout or an unset default?).

The **Functional Options Pattern** defines configuration as functions that mutate or validate an unexported struct pointer.

### Implementation

```go
package idiomatic

import (
	"errors"
	"fmt"
	"strings"
	"time"
)

type Server struct {
	host       string
	port       int
	timeout    time.Duration
	maxConns   int
	tlsEnabled bool
	rateLimit  int
}

type Option func(*Server) error

func WithHost(host string) Option {
	return func(s *Server) error {
		host = strings.TrimSpace(host)
		if host == "" {
			return errors.New("server host cannot be empty")
		}
		s.host = host
		return nil
	}
}

func WithPort(port int) Option {
	return func(s *Server) error {
		if port < 1 || port > 65535 {
			return fmt.Errorf("invalid port %d", port)
		}
		s.port = port
		return nil
	}
}

func WithTimeout(timeout time.Duration) Option {
	return func(s *Server) error {
		if timeout <= 0 {
			return errors.New("server timeout must be positive")
		}
		s.timeout = timeout
		return nil
	}
}

func WithTLS(enabled bool) Option {
	return func(s *Server) error {
		s.tlsEnabled = enabled
		return nil
	}
}

func NewServer(opts ...Option) (*Server, error) {
	// Sensible defaults
	srv := &Server{
		host:       "127.0.0.1",
		port:       8080,
		timeout:    30 * time.Second,
		maxConns:   100,
		tlsEnabled: false,
		rateLimit:  1000,
	}

	for _, opt := range opts {
		if opt == nil {
			continue
		}
		if err := opt(srv); err != nil {
			return nil, fmt.Errorf("failed to apply server option: %w", err)
		}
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
Go does not have method overloading, default arguments, or optional named parameters. Functional options allow library authors to extend configuration APIs over time without breaking backward compatibility or requiring callers to specify irrelevant fields.

### Comparison to GoF Patterns
- **GoF Builder Pattern**: In classic OOP, the Builder pattern requires creating a separate `ServerBuilder` class with setter methods and state storage. Functional Options achieves the same builder benefits in a single constructor function using first-class functions (closures), eliminating builder class proliferation and boilerplate.

### When to Use & When NOT to Use

#### When to Use
- Constructors for structs with multiple optional parameters, timeouts, credentials, or sensible defaults.
- Public library or package APIs where configuration options will expand over time without breaking existing callers.

#### When NOT to Use
- Simple internal structs with 1-2 mandatory fields where standard constructor parameters or struct literals are clearer and simpler.

---

## 2. Goroutine & Channel Pipelines

### Intent & Problem
Batch processing large data streams sequentially underutilizes multi-core CPUs and causes memory bottlenecks when holding entire datasets in memory.

In Go, **Pipelines** connect stages of processing via directional channels (`<-chan T`). Each stage runs in its own goroutine, streaming items asynchronously with backpressure.

### Implementation

```go
func Generator(ctx context.Context, nums ...int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for _, n := range nums {
            select {
            case <-ctx.Done():
                return
            case out <- n:
            }
        }
    }()
    return out
}

func SquareStage(ctx context.Context, in <-chan int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for n := range in {
            select {
            case <-ctx.Done():
                return
            case out <- n * n:
            }
        }
    }()
    return out
}
```

### Comparison to GoF Patterns
- **GoF Iterator Pattern**: Iterators in OOP require imperative `hasNext()` / `next()` cursor methods and synchronization for concurrent consumption. Go channels natively function as thread-safe, non-blocking or blocking iterators over streams (`for val := range ch`).
- **GoF Pipeline / Active Object**: Active Objects serialize requests via thread queues. In Go, channels and select statements provide lock-free concurrency directly at the language runtime level.

### When to Use & When NOT to Use

#### When to Use
- Multi-stage data processing streams requiring bounded memory and asynchronous backpressure.
- Parallel compute or I/O workloads benefiting from concurrent fan-out and fan-in worker pools.

#### When NOT to Use
- Simple synchronous transformations over small in-memory collections where plain slices and `for` loops have significantly lower overhead and fewer moving parts.
