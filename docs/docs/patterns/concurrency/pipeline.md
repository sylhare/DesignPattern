---
id: pipeline
title: Pipeline Pattern
sidebar_label: Pipeline
description: Concurrency pattern organizing processing into a sequence of discrete stages connected by channels or buffers.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Pipeline Pattern

The **Pipeline Pattern** (also known as *Pipes and Filters* or *Fan-Out/Fan-In Pipeline*) is a concurrency pattern that structures data processing into discrete sequential stages connected by communication channels or queues. Each stage performs a specific transformation and passes the result downstream.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a car wash conveyor belt. One station rinses the car, the next applies soap, the third scrubs, and the last dries it—all at the same time on different cars. Rather than washing one car from start to finish before the next enters, each station stays busy and cars leave the tunnel continuously.

Monolithic batch-processing pipelines force an entire dataset through one operation before starting the next (e.g. read 100,000 records, then parse all 100,000, then filter all, then write all). This causes:
1. High memory consumption storing intermediate collections.
2. Low CPU utilization, since cores sit idle waiting for I/O operations.
3. High latency before first results are produced.

The Pipeline pattern solves this by:
- Streaming data through independent, concurrent stages.
- Allowing upstream stages to produce item `N + 1` while downstream stages are still processing item `N`.
- Scaling individual bottlenecks via Fan-Out (parallel workers per stage) and Fan-In (merging results).

---

## Structural Diagram

```mermaid
flowchart LR
    In([Input Data]) --> Stage1[Stage 1: Generate / Read]
    Stage1 --> Ch1[Channel 1]
    Ch1 --> Worker1[Worker A]
    Ch1 --> Worker2[Worker B]
    Worker1 --> Ch2[Channel 2]
    Worker2 --> Ch2
    Ch2 --> Stage3[Stage 3: Fan-In & Aggregate]
    Stage3 --> Out([Output Results])
```

---

## When to Use & When NOT to Use

### When to Use
- When processing streams of data that require multiple distinct transformations (ETL pipelines, media transcoding, analytics streams).
- When individual transformation steps have different resource profiles (e.g., Stage 1 is I/O-bound, Stage 2 is CPU-bound).
- When backpressure management between stages is necessary to avoid out-of-memory errors.

### When NOT to Use
- When stages are tightly coupled and cannot process items independently.
- When dataset size is negligible and channel synchronization overhead exceeds sequential computation cost.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`examples/typescript/src/patterns/concurrency/pipeline.ts`](https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/concurrency/pipeline.ts)

```typescript
export type PipelineStage<TIn, TOut> = (input: TIn) => Promise<TOut> | TOut;

export class AsyncPipeline<TIn, TOut> {
  private constructor(private stages: Array<(input: unknown) => Promise<unknown> | unknown>) {}

  static create<T>(): AsyncPipeline<T, T> {
    return new AsyncPipeline<T, T>([]);
  }

  pipe<TNext>(stage: PipelineStage<TOut, TNext>): AsyncPipeline<TIn, TNext> {
    return new AsyncPipeline<TIn, TNext>([
      ...this.stages,
      stage as (input: unknown) => Promise<unknown> | unknown,
    ]);
  }

  async process(input: TIn): Promise<TOut> {
    let current: unknown = input;
    for (const stage of this.stages) {
      current = await stage(current);
    }
    return current as TOut;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`examples/go/pkg/patterns/concurrency/pipeline.go`](https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/concurrency/pipeline.go) · See also [Go Idiomatic Channel Pipelines](../../idiomatic/go.md#2-goroutine--channel-pipelines) for `context.Context` cancellation.

```go
package concurrency

import "sync"

func Generate(nums ...int) <-chan int {
	out := make(chan int, len(nums))
	go func() { defer close(out); for _, n := range nums { out <- n } }()
	return out
}

func FanOut(in <-chan int, workers int, fn func(int) int) []<-chan int {
	channels := make([]<-chan int, workers)
	for i := 0; i < workers; i++ {
		out := make(chan int)
		channels[i] = out
		go func(ch chan int) { defer close(ch); for n := range in { ch <- fn(n) } }(out)
	}
	return channels
}

func FanIn(channels ...<-chan int) <-chan int {
	out := make(chan int)
	var wg sync.WaitGroup
	for _, ch := range channels {
		wg.Add(1)
		go func(c <-chan int) { defer wg.Done(); for val := range c { out <- val } }(ch)
	}
	go func() { wg.Wait(); close(out) }()
	return out
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`examples/python/src/design_patterns/patterns/concurrency/pipeline.py`](https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/concurrency/pipeline.py)

```python
import asyncio
from typing import Any, Callable, Generic, List, Optional, TypeVar

TIn = TypeVar("TIn")
TOut = TypeVar("TOut")

class AsyncPipeline(Generic[TIn, TOut]):
    def __init__(self, stages: Optional[List[Callable[[Any], Any]]] = None) -> None:
        self._stages = list(stages) if stages else []

    @classmethod
    def create(cls) -> "AsyncPipeline[Any, Any]":
        return AsyncPipeline([])

    def pipe(self, stage: Callable[[TOut], Any]) -> "AsyncPipeline[TIn, Any]":
        return AsyncPipeline(self._stages + [stage])

    async def process(self, input_val: TIn) -> TOut:
        current: Any = input_val
        for stage in self._stages:
            current = await stage(current) if asyncio.iscoroutinefunction(stage) else stage(current)
        return current
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::sync::mpsc::{channel, Receiver};
use std::thread;

pub fn pipeline_stage1(numbers: Vec<i32>) -> Receiver<i32> {
    let (tx, rx) = channel();
    thread::spawn(move || {
        for n in numbers { tx.send(n * 2).unwrap(); }
    });
    rx
}

pub fn pipeline_stage2(in_rx: Receiver<i32>) -> Receiver<String> {
    let (tx, rx) = channel();
    thread::spawn(move || {
        while let Ok(n) = in_rx.recv() {
            tx.send(format!("Formatted: {n}")).unwrap();
        }
    });
    rx
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.function.Function;

public class AsyncPipeline<I, O> {
    private final Function<I, CompletableFuture<O>> runner;

    private AsyncPipeline(Function<I, CompletableFuture<O>> runner) {
        this.runner = runner;
    }

    public static <T> AsyncPipeline<T, T> start() {
        return new AsyncPipeline<>(CompletableFuture::completedFuture);
    }

    public <R> AsyncPipeline<I, R> pipe(Function<O, R> stage, Executor executor) {
        return new AsyncPipeline<>(input ->
            runner.apply(input).thenApplyAsync(stage, executor)
        );
    }

    public CompletableFuture<O> execute(I input) {
        // ... chain additional stages or attach error handlers
        return runner.apply(input);
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import kotlinx.coroutines.flow.*

// Kotlin Coroutines Flow natively implements asynchronous reactive pipelines
fun processPipeline(input: Flow<Int>): Flow<String> = input
    .map { it * 2 }            // Stage 1
    .filter { it % 4 == 0 }    // Stage 2
    .map { "Output: $it" }     // Stage 3
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Go Concurrency Patterns**: [Pipelines and cancellation — The Go Blog](https://go.dev/blog/pipelines).
- **Java Documentation**: [`CompletableFuture` — Java SE API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html).
- **Kotlin Documentation**: [Asynchronous Flow — Kotlin Docs](https://kotlinlang.org/docs/flow.html).
- **POSA1**: Frank Buschmann et al., *Pattern-Oriented Software Architecture, Volume 1* (Pipes and Filters).
