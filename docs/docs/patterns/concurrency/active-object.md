---
id: active-object
title: Active Object Pattern
sidebar_label: Active Object
description: Concurrency pattern decoupling method execution from method invocation to enhance concurrency and simplify synchronized access.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Active Object Pattern

The **Active Object Pattern** decouples method execution from method invocation for objects that reside in their own thread of control. The goal is to introduce concurrency, simplify multithreaded synchronization, and eliminate explicit mutex locks in client callers.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a busy restaurant kitchen. Diners do not walk into the kitchen to cook their own meals or fight over the stove; instead, a server writes each order on a ticket, places it on the kitchen rail, and hands the diner a buzzer. The chef works through tickets one by one at the stove and triggers the buzzer when the dish is ready.

When multiple threads concurrently call methods on a shared mutable object, coarse-grained mutex locking causes thread contention, priority inversion, and deadlocks. Furthermore, clients calling long-running tasks synchronously freeze until the method returns.

The Active Object pattern solves this by:
- Providing a **Proxy** that exposes the object's public API to clients.
- Converting method invocations into **Method Request** command objects.
- Enqueueing requests into an **Activation List** (thread-safe message queue).
- Using a dedicated **Scheduler** / event loop thread to dequeue and execute requests sequentially on the **Servant**.
- Returning a **Future** / **Promise** immediately to callers to receive asynchronous results.

---

## Structural Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Proxy as ActiveObjectProxy
    participant Queue as ActivationList (Queue)
    participant Scheduler as SchedulerThread
    participant Servant as ConcreteServant

    Client->>Proxy: invokeMethod(params)
    Proxy->>Queue: enqueue(MethodRequest)
    Proxy-->>Client: return Future / Promise
    loop Event Loop
        Scheduler->>Queue: dequeue()
        Scheduler->>Servant: execute(MethodRequest)
        Servant-->>Scheduler: result
        Scheduler-->>Client: resolve Future / Promise
    end
```

---

## When to Use & When NOT to Use

### When to Use
- When multiple threads need to access shared mutable resources without complex manual lock synchronization.
- When you want to decouple long-running operations from caller threads (Actor model foundations, Akka, Node.js event loops).
- When method calls need to be prioritized, scheduled, or queued safely across thread boundaries.

### When NOT to Use
- When invocations are lightweight and CPU-bound, where queue allocation and thread hopping overhead exceed lock overhead.
- When synchronous immediate results are required without future/promise handling.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class ActiveObject<T> {
  private queue: Array<() => Promise<void>> = [];
  private running = false;

  enqueue<R>(operation: () => R | Promise<R>): Promise<R> {
    return new Promise<R>((resolve, reject) => {
      this.queue.push(async () => {
        try {
          const res = await operation();
          resolve(res);
        } catch (err) {
          reject(err);
        }
      });
      this.processQueue();
    });
  }

  private async processQueue(): Promise<void> {
    if (this.running) return;
    this.running = true;
    while (this.queue.length > 0) {
      const task = this.queue.shift();
      if (task) await task();
    }
    this.running = false;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package concurrency

type MethodRequest struct {
	task   func() any
	result chan any
}

type ActiveObject struct {
	requests chan MethodRequest
}

func NewActiveObject(bufferSize int) *ActiveObject {
	ao := &ActiveObject{
		requests: make(chan MethodRequest, bufferSize),
	}
	go ao.scheduler()
	return ao
}

func (ao *ActiveObject) scheduler() {
	for req := range ao.requests {
		req.result <- req.task()
	}
}

func (ao *ActiveObject) Invoke(task func() any) <-chan any {
	res := make(chan any, 1)
	ao.requests <- MethodRequest{task: task, result: res}
	return res
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import asyncio
from typing import Any, Callable, Coroutine

class ActiveObject:
    def __init__(self) -> None:
        self._queue: asyncio.Queue = asyncio.Queue()
        self._task = asyncio.create_task(self._scheduler())

    async def _scheduler(self) -> None:
        while True:
            coro_func, future = await self._queue.get()
            try:
                res = await coro_func()
                future.set_result(res)
            except Exception as e:
                future.set_exception(e)
            finally:
                self._queue.task_done()

    async def invoke(self, coro_func: Callable[[], Coroutine[Any, Any, Any]]) -> Any:
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        await self._queue.put((coro_func, future))
        return await future
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::sync::mpsc::{channel, Sender};
use std::thread;

type Task = Box<dyn FnOnce() + Send + 'static>;

pub struct ActiveObject {
    sender: Sender<Task>,
}

impl ActiveObject {
    pub fn new() -> Self {
        let (sender, receiver) = channel::<Task>();
        thread::spawn(move || {
            while let Ok(task) = receiver.recv() {
                task();
            }
        });
        Self { sender }
    }

    pub fn invoke<F>(&self, task: F)
    where
        F: FnOnce() + Send + 'static,
    {
        let _ = self.sender.send(Box::new(task));
    }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.concurrent.*;

public class ActiveObject {
    private final ExecutorService scheduler = Executors.newSingleThreadExecutor();

    public <T> CompletableFuture<T> invoke(Callable<T> task) {
        CompletableFuture<T> future = new CompletableFuture<>();
        scheduler.submit(() -> {
            try {
                future.complete(task.call());
            } catch (Exception e) {
                future.completeExceptionally(e);
            }
        });
        return future;
    }

    public void shutdown() {
        scheduler.shutdown();
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel

class ActiveObject(scope: CoroutineScope) {
    private val channel = Channel<suspend () -> Unit>(Channel.UNLIMITED)

    init {
        scope.launch {
            for (task in channel) {
                task()
            }
        }
    }

    suspend fun <T> invoke(action: suspend () -> T): Deferred<T> = coroutineScope {
        val result = CompletableDeferred<T>()
        channel.send {
            try {
                result.complete(action())
            } catch (e: Exception) {
                result.completeExceptionally(e)
            }
        }
        result
    }
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **POSA2**: Douglas C. Schmidt et al., *Pattern-Oriented Software Architecture, Volume 2: Patterns for Concurrent and Networked Objects* (Active Object).
- **Original Paper**: R. Greg Lavender & Douglas C. Schmidt, [*Active Object: An Object Behavioral Pattern for Concurrent Programming*](https://www.dre.vanderbilt.edu/~schmidt/PDF/Act-Obj.pdf).
- **Go Concurrency**: [Share Memory By Communicating — The Go Blog](https://go.dev/blog/codelab-share).
