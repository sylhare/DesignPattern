---
id: worker-pool
title: Worker Pool Pattern
sidebar_label: Worker Pool
description: Concurrency pattern managing a fixed pool of worker threads or goroutines to execute tasks concurrently while bounding resource usage.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Worker Pool Pattern

The **Worker Pool Pattern** (also known as *Thread Pool*) maintains a fixed or dynamic pool of worker threads,
goroutines, or async worker coroutines to process incoming tasks from a shared work queue.
It limits the total number of concurrently executing tasks, preventing resource exhaustion while maximizing throughput.


## Problem Solved & Intent

### Real-World Analogy

Think of a bank branch with four teller windows and a single velvet-rope queue. Even if fifty customers walk in at once,
they wait in line and step up as soon as one of the four tellers finishes. Work stays steady,
and the floor never runs out of space.

Spawning an unbounded number of OS threads or async tasks for every incoming request (e.g.
`10,000` concurrent requests) quickly crashes an application through:
1. Out-of-memory errors due to thread stack allocations.
2. Crippling CPU context-switching overhead.
3. Overwhelming downstream databases or third-party APIs with connection flooding.

The Worker Pool pattern solves this by:
- Allocating a bounded pool of `N` workers matching CPU cores or available I/O capacity.
- Buffering incoming work in a thread-safe task queue.
- Reusing existing workers rather than continuously creating and destroying threads.
- Providing controlled throughput and smooth backpressure during traffic spikes.


## Structural Diagram

```escalidraw
{
  "elements": [
    {
      "id": "wp_client",
      "type": "rectangle",
      "x": 20,
      "y": 110,
      "width": 160,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_client_text",
      "type": "text",
      "x": 20,
      "y": 130,
      "width": 160,
      "height": 30,
      "text": "Client / Producer",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_arr_submit",
      "type": "arrow",
      "x": 180,
      "y": 145,
      "width": 120,
      "height": 0,
      "points": [[0, 0], [120, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_arr_submit_text",
      "type": "text",
      "x": 180,
      "y": 118,
      "width": 120,
      "height": 20,
      "text": "submit task",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_queue",
      "type": "rectangle",
      "x": 300,
      "y": 110,
      "width": 150,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_queue_text",
      "type": "text",
      "x": 300,
      "y": 130,
      "width": 150,
      "height": 30,
      "text": "Work Queue",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_arr_w1",
      "type": "arrow",
      "x": 450,
      "y": 125,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [110, -75]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_arr_w2",
      "type": "arrow",
      "x": 450,
      "y": 145,
      "width": 110,
      "height": 0,
      "points": [[0, 0], [110, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_arr_w3",
      "type": "arrow",
      "x": 450,
      "y": 165,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [110, 75]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_worker1",
      "type": "rectangle",
      "x": 560,
      "y": 20,
      "width": 130,
      "height": 60,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_worker1_text",
      "type": "text",
      "x": 560,
      "y": 35,
      "width": 130,
      "height": 30,
      "text": "Worker 1",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_worker2",
      "type": "rectangle",
      "x": 560,
      "y": 115,
      "width": 130,
      "height": 60,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_worker2_text",
      "type": "text",
      "x": 560,
      "y": 130,
      "width": 130,
      "height": 30,
      "text": "Worker 2",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_worker3",
      "type": "rectangle",
      "x": 560,
      "y": 210,
      "width": 130,
      "height": 60,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_worker3_text",
      "type": "text",
      "x": 560,
      "y": 225,
      "width": 130,
      "height": 30,
      "text": "Worker 3",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "wp_arr_res1",
      "type": "arrow",
      "x": 690,
      "y": 50,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [110, 75]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_arr_res2",
      "type": "arrow",
      "x": 690,
      "y": 145,
      "width": 110,
      "height": 0,
      "points": [[0, 0], [110, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_arr_res3",
      "type": "arrow",
      "x": 690,
      "y": 240,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [110, -75]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "wp_results",
      "type": "rectangle",
      "x": 800,
      "y": 110,
      "width": 160,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "wp_results_text",
      "type": "text",
      "x": 800,
      "y": 130,
      "width": 160,
      "height": 30,
      "text": "Results Channel",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```


## When to Use & When NOT to Use

### When to Use
- When executing numerous short-to-medium-lived tasks concurrently.
- When resource consumption (CPU cores, memory, DB connection limits) must be strictly bounded.
- When task submission rate fluctuates with high peak bursts.

### When NOT to Use
- When tasks block indefinitely on external events without timeouts, which can starve the pool.
- In low-concurrency environments where creating a worker pool introduces unnecessary complexity.


## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

> Source: [`examples/typescript/src/patterns/concurrency/worker-pool.ts`][1]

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

> Source: [`examples/go/pkg/patterns/concurrency/worker_pool.go`][2]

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

> Source: [`examples/python/src/design_patterns/patterns/concurrency/worker_pool.py`][3]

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

> Source: [`examples/rust/src/patterns/concurrency/worker_pool.rs`][4]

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


## Further Reading & References

- **Rust Book**: [Building a Multithreaded Web Server (ThreadPool) - The Rust Programming Language][5].
- **Go by Example**: [Worker Pools - Go by Example][6].
- **Java Documentation**: [`ExecutorService` - Java SE API][7].
- **Java Concurrency**: Brian Goetz et al., *Java Concurrency in Practice* (Chapter 6 & 8: Task Execution and Applying Thread Pools).

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/concurrency/worker-pool.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/concurrency/worker_pool.go
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/concurrency/worker_pool.py
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/rust/src/patterns/concurrency/worker_pool.rs
[5]: https://doc.rust-lang.org/book/ch21-02-multithreaded.html
[6]: https://gobyexample.com/worker-pools
[7]: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ExecutorService.html
