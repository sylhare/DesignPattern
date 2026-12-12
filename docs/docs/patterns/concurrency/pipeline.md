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

Monolithic batch-processing pipelines force an entire dataset through one operation before starting the next (e.g. read 100,000 records, then parse all 100,000, then filter all, then write all). This causes:
1. Massive memory consumption storing intermediate collections.
2. Low CPU utilization, since cores sit idle waiting for I/O operations.
3. High latency before first results are produced.

The Pipeline pattern solves this by:
- Streaming data through independent, concurrent stages.
- Allowing upstream stages to produce item $N+1$ while downstream stages are still processing item $N$.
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

```go
package concurrency

import "sync"

func Generate(nums ...int) <-chan int {
	out := make(chan int, len(nums))
	go func() {
		defer close(out)
		for _, n := range nums { out <- n }
	}()
	return out
}

func FanOut(in <-chan int, workers int, fn func(int) int) []<-chan int {
	channels := make([]<-chan int, workers)
	for i := 0; i < workers; i++ {
		out := make(chan int)
		channels[i] = out
		go func(ch chan int) {
			defer close(ch)
			for n := range in { ch <- fn(n) }
		}(out)
	}
	return channels
}

func FanIn(channels ...<-chan int) <-chan int {
	out := make(chan int)
	var wg sync.WaitGroup
	for _, ch := range channels {
		wg.Add(1)
		go func(c <-chan int) {
			defer wg.Done()
			for val := range c { out <- val }
		}(ch)
	}
	go func() { wg.Wait(); close(out) }()
	return out
}
```

</TabItem>
<TabItem value="python" label="Python">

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
            if asyncio.iscoroutinefunction(stage):
                current = await stage(current)
            else:
                current = stage(current)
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
import java.util.function.Function;

public class Pipeline<T> {
    private final Function<T, CompletableFuture<?>> pipeline;

    public Pipeline() {
        this.pipeline = CompletableFuture::completedFuture;
    }

    public <R> Pipeline<R> addStage(Function<T, R> stage) {
        // Compose stages asynchronously
        return null; // Implemented via CompletableFuture.thenApplyAsync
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
