---
id: worker-pool
title: Worker Pool Pattern
sidebar_label: Worker Pool
description: Concurrency pattern managing a fixed pool of worker threads or goroutines to execute tasks concurrently while bounding resource usage.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Worker Pool Pattern

The **Worker Pool Pattern** (also known as *Thread Pool*) maintains a fixed or dynamic pool of worker threads, goroutines, or async worker coroutines to process incoming tasks from a shared work queue. It limits the total number of concurrently executing tasks, preventing resource exhaustion while maximizing throughput.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a bank branch with four teller windows and a single velvet-rope queue. Even if fifty customers walk in at once, the bank does not hire fifty temporary tellers; instead, customers wait in line and step up as soon as one of the four tellers finishes. Work stays steady, and the floor never runs out of space.

Spawning an unbounded number of OS threads or async tasks for every incoming request (e.g. `10,000` concurrent requests) quickly crashes an application through:
1. Out-of-memory errors due to thread stack allocations.
2. Crippling CPU context-switching overhead.
3. Overwhelming downstream databases or third-party APIs with connection flooding.

The Worker Pool pattern solves this by:
- Allocating a bounded pool of `N` workers matching CPU cores or available I/O capacity.
- Buffering incoming work in a thread-safe task queue.
- Reusing existing workers rather than continuously creating and destroying threads.
- Providing controlled throughput and smooth backpressure during traffic spikes.

---

## Structural Diagram

```mermaid
flowchart TD
    Client[Client / Producer] -->|submit task| Queue[(Work Queue)]
    Queue --> Worker1[Worker 1]
    Queue --> Worker2[Worker 2]
    Queue --> Worker3[Worker 3]
    Queue --> WorkerN[Worker N]
    Worker1 --> Results[(Results Channel)]
    Worker2 --> Results
    Worker3 --> Results
    WorkerN --> Results
```

---

## When to Use & When NOT to Use

### When to Use
- When executing numerous short-to-medium-lived tasks concurrently.
- When resource consumption (CPU cores, memory, DB connection limits) must be strictly bounded.
- When task submission rate fluctuates with high peak bursts.

### When NOT to Use
- When tasks block indefinitely on external events without timeouts, which can starve the pool.
- In low-concurrency environments where creating a worker pool introduces unnecessary complexity.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`examples/typescript/src/patterns/concurrency/worker-pool.ts`](https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/concurrency/worker-pool.ts)

```typescript
export type Task<T> = () => Promise<T>;

export class WorkerPool {
  private runningWorkers = 0;
  private readonly queue: Array<() => void> = [];

  constructor(private readonly concurrency: number) {}

  async run<T>(task: Task<T>): Promise<T> {
    if (this.runningWorkers >= this.concurrency) {
      await new Promise<void>((resolve) => this.queue.push(resolve));
    }

    this.runningWorkers++;
    try {
      return await task();
    } finally {
      this.runningWorkers--;
      this.queue.shift()?.();
    }
  }

  async runAll<T, R>(items: T[], fn: (item: T) => Promise<R>): Promise<R[]> {
    return Promise.all(items.map((item) => this.run(() => fn(item))));
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

> Source: [`examples/go/pkg/patterns/concurrency/worker_pool.go`](https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/concurrency/worker_pool.go)

```go
package concurrency

import "sync"

type Job struct{ ID, Input int }
type Result struct{ JobID, Output int }

type WorkerPool struct{ numWorkers int }

func NewWorkerPool(workers int) *WorkerPool { return &WorkerPool{numWorkers: workers} }

func (wp *WorkerPool) Process(jobs []Job, processFn func(Job) Result) []Result {
	jobsCh := make(chan Job, len(jobs))
	resultsCh := make(chan Result, len(jobs))
	var wg sync.WaitGroup

	for i := 0; i < wp.numWorkers; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for job := range jobsCh { resultsCh <- processFn(job) }
		}()
	}

	for _, j := range jobs { jobsCh <- j }
	close(jobsCh)
	wg.Wait()
	close(resultsCh)

	// ... collect results from resultsCh
	var results []Result
	for res := range resultsCh { results = append(results, res) }
	return results
}
```

</TabItem>
<TabItem value="python" label="Python">

> Source: [`examples/python/src/design_patterns/patterns/concurrency/worker_pool.py`](https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/concurrency/worker_pool.py)

```python
import asyncio
from typing import Any, Callable, Coroutine, List, TypeVar

T = TypeVar("T")
R = TypeVar("R")

class WorkerPool:
    def __init__(self, concurrency: int) -> None:
        self._semaphore = asyncio.Semaphore(concurrency)
        self._active_workers = 0

    async def run(self, coro_func: Callable[[], Coroutine[Any, Any, T]]) -> T:
        async with self._semaphore:
            self._active_workers += 1
            try:
                return await coro_func()
            finally:
                self._active_workers -= 1

    async def run_all(self, items: List[T], fn: Callable[[T], Coroutine[Any, Any, R]]) -> List[R]:
        tasks = [self.run(lambda item=x: fn(item)) for x in items]
        return await asyncio.gather(*tasks)
```

</TabItem>
<TabItem value="rust" label="Rust">

> Source: [`examples/rust/src/patterns/concurrency/worker_pool.rs`](https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/concurrency/worker_pool.rs)

```rust
use std::sync::{mpsc, Arc, Mutex};
use std::thread;

type Job = Box<dyn FnOnce() + Send + 'static>;

pub struct WorkerPool {
    workers: Vec<thread::JoinHandle<()>>,
    sender: Option<mpsc::Sender<Job>>,
}

impl WorkerPool {
    pub fn new(size: usize) -> Self {
        let (sender, receiver) = mpsc::channel();
        let receiver = Arc::new(Mutex::new(receiver));
        let workers = (0..size)
            .map(|_| {
                let rx = Arc::clone(&receiver);
                thread::spawn(move || {
                    while let Ok(job) = rx.lock().unwrap().recv() { job(); }
                })
            })
            .collect();
        Self { workers, sender: Some(sender) }
    }

    pub fn execute<F: FnOnce() + Send + 'static>(&self, f: F) {
        if let Some(ref sender) = self.sender { let _ = sender.send(Box::new(f)); }
    }
    // ... Drop implementation joins worker handles cleanly
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

public class WorkerPoolDemo {
    public static void main(String[] args) throws Exception {
        int poolSize = Runtime.getRuntime().availableProcessors();
        try (ExecutorService pool = Executors.newFixedThreadPool(poolSize)) {
            Future<Integer> result = pool.submit(() -> 42 * 2);
            System.out.println("Result: " + result.get());
        }
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import kotlinx.coroutines.*
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit

class WorkerPool(private val concurrency: Int) {
    private val semaphore = Semaphore(concurrency)

    suspend fun <T, R> processAll(items: List<T>, action: suspend (T) -> R): List<R> =
        coroutineScope {
            items.map { item ->
                async {
                    semaphore.withPermit {
                        action(item)
                    }
                }
            }.awaitAll()
        }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Rust Book**: [Building a Multithreaded Web Server (ThreadPool) — The Rust Programming Language](https://doc.rust-lang.org/book/ch21-02-multithreaded.html).
- **Go by Example**: [Worker Pools — Go by Example](https://gobyexample.com/worker-pools).
- **Java Documentation**: [`ExecutorService` — Java SE API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ExecutorService.html).
- **Java Concurrency**: Brian Goetz et al., *Java Concurrency in Practice* (Chapter 6 & 8: Task Execution and Applying Thread Pools).
