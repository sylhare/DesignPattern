---
id: producer-consumer
title: Producer-Consumer Pattern
sidebar_label: Producer-Consumer
description: Concurrency pattern decoupling task generation from task execution via bounded buffers.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Producer-Consumer Pattern

The **Producer-Consumer Pattern** is a classic concurrency design pattern where one or more producers generate data and deposit it into a shared buffer or queue, while one or more consumers extract data from the buffer and process it asynchronously.

---

## Problem Solved & Intent

### Real-World Analogy

Think of a bakery counter between the bakers and the cashiers. Bakers place fresh loaves onto a rack of fixed size, and cashiers take loaves off the rack as customers arrive. If the rack is full, the bakers pause; if it is empty, the cashiers wait—so neither side overwhelms the other.

In many systems, the rate at which data is generated (e.g. incoming network requests, user clickstreams, IoT telemetry) varies dynamically and does not match the rate at which the data can be processed (e.g. database persistence, third-party API calls, heavy disk I/O). Direct synchronous execution couples producers to consumers, leading to thread starvation, high latency, or out-of-memory crashes during spikes.

The Producer-Consumer pattern solves this by:
- Decoupling the production of work from its consumption.
- Introducing a thread-safe bounded buffer that smooths traffic spikes.
- Implementing automatic backpressure: producers block or slow down when the buffer is full, and consumers wait when the buffer is empty.

---

## Structural Diagram

```mermaid
sequenceDiagram
    autonumber
    participant Producer as Producer Thread
    participant Buffer as Bounded Blocking Queue
    participant Consumer as Consumer Thread

    Producer->>Buffer: put(Task 1)
    Producer->>Buffer: put(Task 2)
    Note over Buffer: Bounded buffer holds tasks
    Consumer->>Buffer: take()
    Buffer-->>Consumer: Task 1
    Consumer->>Consumer: process(Task 1)
    Consumer->>Buffer: take()
    Buffer-->>Consumer: Task 2
    Consumer->>Consumer: process(Task 2)
```

---

## When to Use & When NOT to Use

### When to Use
- When work items are generated and processed at variable, asynchronous rates.
- When you want to decouple the identity, thread lifecycle, and throughput of producers from consumers.
- When managing backpressure with bounded queues is required to prevent memory exhaustion.

### When NOT to Use
- When tasks must execute immediately with synchronous, low-latency return values to the producer.
- When buffer queue allocation overhead exceeds the execution time of tiny operations.

---

## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export class AsyncBoundedQueue<T> {
  private readonly queue: T[] = [];
  private readonly waitingConsumers: Array<(item: T) => void> = [];
  private readonly waitingProducers: Array<() => void> = [];

  constructor(private readonly capacity: number) {}

  async produce(item: T): Promise<void> {
    if (this.queue.length >= this.capacity) {
      await new Promise<void>((resolve) => this.waitingProducers.push(resolve));
    }
    this.queue.push(item);
    const consumer = this.waitingConsumers.shift();
    if (consumer) {
      consumer(this.queue.shift()!);
    }
  }

  async consume(): Promise<T> {
    if (this.queue.length > 0) {
      const item = this.queue.shift()!;
      const producer = this.waitingProducers.shift();
      if (producer) producer();
      return item;
    }
    return new Promise<T>((resolve) => this.waitingConsumers.push(resolve));
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

```go
package concurrency

// In Go, buffered channels natively implement the Producer-Consumer pattern
func RunProducerConsumer(items []int, bufferSize int) []int {
	ch := make(chan int, bufferSize)
	done := make(chan []int)

	// Producer
	go func() {
		for _, item := range items {
			ch <- item // blocks if buffer is full
		}
		close(ch)
	}()

	// Consumer
	go func() {
		var processed []int
		for val := range ch { // blocks if buffer is empty
			processed = append(processed, val*2)
		}
		done <- processed
	}()

	return <-done
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
import asyncio
from typing import List

async def producer(queue: asyncio.Queue, items: List[int]) -> None:
    for item in items:
        await queue.put(item)  # Blocks when full if bounded

async def consumer(queue: asyncio.Queue, results: List[int], count: int) -> None:
    for _ in range(count):
        item = await queue.get()
        results.append(item * 2)
        queue.task_done()

async def run_producer_consumer(items: List[int]) -> List[int]:
    queue: asyncio.Queue = asyncio.Queue(maxsize=10)
    results: List[int] = []
    prod_task = asyncio.create_task(producer(queue, items))
    cons_task = asyncio.create_task(consumer(queue, results, len(items)))
    await asyncio.gather(prod_task, cons_task)
    return results
```

</TabItem>
<TabItem value="rust" label="Rust">

```rust
use std::sync::mpsc::sync_channel;
use std::thread;

pub fn run_producer_consumer(items: Vec<i32>, bound: usize) -> Vec<i32> {
    let (tx, rx) = sync_channel(bound);

    let producer = thread::spawn(move || {
        for item in items {
            tx.send(item).unwrap(); // Blocks when channel reaches bound
        }
    });

    let consumer = thread::spawn(move || {
        let mut results = Vec::new();
        while let Ok(val) = rx.recv() {
            results.push(val * 2);
        }
        results
    });

    producer.join().unwrap();
    consumer.join().unwrap()
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;

public class ProducerConsumerDemo {
    public static void main(String[] args) throws InterruptedException {
        BlockingQueue<Integer> queue = new ArrayBlockingQueue<>(10);

        Thread producer = new Thread(() -> {
            try {
                for (int i = 0; i < 5; i++) queue.put(i);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });

        Thread consumer = new Thread(() -> {
            try {
                for (int i = 0; i < 5; i++) {
                    int val = queue.take();
                    System.out.println("Consumed: " + val);
                }
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });

        producer.start();
        consumer.start();
        producer.join();
        consumer.join();
    }
}
```

</TabItem>
<TabItem value="kotlin" label="Kotlin">

```kotlin
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel

suspend fun runProducerConsumer(items: List<Int>): List<Int> = coroutineScope {
    val channel = Channel<Int>(capacity = 10)
    val results = mutableListOf<Int>()

    val producer = launch {
        for (item in items) {
            channel.send(item)
        }
        channel.close()
    }

    val consumer = launch {
        for (item in channel) {
            results.add(item * 2)
        }
    }

    producer.join()
    consumer.join()
    results
}
```

</TabItem>
</Tabs>

---

## Further Reading & References

- **Java Concurrency**: Brian Goetz et al., *Java Concurrency in Practice* (Chapter 5: Blocking Queues and the Producer-Consumer Pattern).
- **Java Documentation**: [`BlockingQueue` — Java SE API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/BlockingQueue.html).
- **Python Documentation**: [`asyncio.Queue` — Python Docs](https://docs.python.org/3/library/asyncio-queue.html).
- **Effective Go**: [Channels — Effective Go](https://go.dev/doc/effective_go#channels).
