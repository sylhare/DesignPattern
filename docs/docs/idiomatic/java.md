---
id: java
title: Java Modern Patterns
sidebar_label: Java
description: "Modern Java 21 idioms: Record Pattern Matching, Sealed Types, and Virtual Threads (Project Loom)."
---

# Java Modern Patterns

Modern Java (Java 21 LTS) has fundamentally evolved beyond verbose, class-heavy object-oriented hierarchies. By embracing **Data-Oriented Programming (DOP)**—powered by Records, Sealed Interfaces, and Pattern Matching—and **Project Loom Virtual Threads**, Java provides lightweight concurrency and expressive algebraic domain modeling.

---

## 1. Sealed Types & Record Pattern Matching

### Intent & Problem
Classic Java applications often model domain state using class hierarchies with abstract methods or the GoF Visitor pattern. Adding new operations across class hierarchies required modifying every class or adding Visitor double-dispatch ceremony. Furthermore, inspecting and extracting fields from payloads resulted in verbose `instanceof` checks and explicit casting.

In Java 21, **Sealed Interfaces**, **Records**, and **Pattern Matching for `switch`** allow modeling closed algebraic data types with compile-time exhaustiveness checking and direct component deconstruction.

### Implementation

```java
package com.designpattern.patterns.idiomatic;

import java.util.Locale;

public class RecordPatternMatching {

    // Sealed algebraic hierarchy
    public sealed interface PaymentMethod permits CreditCard, BankTransfer, Crypto, Cash {}

    public record CreditCard(String cardNumber, String holder, int expiryYear) implements PaymentMethod {}
    public record BankTransfer(String iban, String bic) implements PaymentMethod {}
    public record Crypto(String walletAddress, String network) implements PaymentMethod {}
    public record Cash(double amountReceived) implements PaymentMethod {}

    public sealed interface OrderStatus permits Placed, Shipped, Delivered, Cancelled {}

    public record Placed(String orderId, double totalAmount) implements OrderStatus {}
    public record Shipped(String orderId, String trackingNumber, String carrier) implements OrderStatus {}
    public record Delivered(String orderId, long timestampEpochMs) implements OrderStatus {}
    public record Cancelled(String orderId, String reason) implements OrderStatus {}

    /**
     * Pattern matching switch with Record deconstruction.
     * Extracts fields directly at the match site.
     */
    public static String formatPayment(PaymentMethod method) {
        return switch (method) {
            case CreditCard(String num, String holder, int year) -> {
                String last4 = num.length() > 4 ? num.substring(num.length() - 4) : num;
                yield "CreditCard ending in " + last4 + " for " + holder + " (exp: " + year + ")";
            }
            case BankTransfer(String iban, String bic) ->
                "BankTransfer to " + iban + " (BIC: " + bic + ")";
            case Crypto(String addr, String net) ->
                "Crypto on " + net + " to " + addr;
            case Cash(double amount) ->
                String.format(Locale.US, "Cash payment of $%.2f", amount);
        };
    }

    /**
     * Guarded pattern matching using 'when' clauses.
     */
    public static String describeOrderStatus(OrderStatus status) {
        return switch (status) {
            case Placed(String id, double total) when total >= 1000.0 ->
                "High-value order " + id + " placed ($" + total + ")";
            case Placed(String id, double total) ->
                "Standard order " + id + " placed ($" + total + ")";
            case Shipped(String id, String tracking, String carrier) ->
                "Order " + id + " shipped via " + carrier + " [" + tracking + "]";
            case Delivered(String id, long ts) ->
                "Order " + id + " delivered at " + ts;
            case Cancelled(String id, String reason) ->
                "Order " + id + " cancelled: " + reason;
        };
    }
}
```

### Comparison to GoF Patterns
- **GoF Visitor Pattern**: In classic Java, extending operations across domain classes required implementing `accept(Visitor)` and `visit(ConcreteType)`. With sealed hierarchies and pattern matching, new operations are written as simple pure functions with a `switch` expression—no double-dispatch or visitor interfaces required.
- **GoF State Pattern**: In GoF, state logic is distributed across mutable state classes. With records and pattern matching, domain states are immutable data snapshots and state transitions are pure expressions.

### When to Use & When NOT to Use

#### When to Use
- Closed domain state hierarchies with compile-time exhaustiveness checking (payments, order statuses, AST nodes, event payloads).
- Data-Oriented Programming (DOP) pipelines where domain models represent pure data and behaviors are externalized into focused functional transformers.

#### When NOT to Use
- Open, extensible framework libraries intended for arbitrary subclassing by external downstream developers.

---

## 2. Virtual Threads Concurrency (Project Loom)

### Intent & Problem
In traditional Java, a `java.lang.Thread` mapped 1:1 to an operating system (OS) kernel thread. Because OS threads consume significant memory (~1MB stack) and context switching is costly, servers were constrained to a few thousand concurrent threads. Developers were forced into complex reactive programming frameworks (WebFlux, RxJava) to handle high concurrency, resulting in hard-to-debug "callback hell" and lost stack traces.

**Project Loom** introduces **Virtual Threads**—lightweight user-mode threads managed by the JVM runtime rather than the OS. Millions of virtual threads can run concurrently using standard blocking I/O APIs.

### Implementation

```java
package com.designpattern.patterns.idiomatic;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

public class VirtualThreadsConcurrency {

    /**
     * Launches a task on a dedicated lightweight virtual thread.
     */
    public static Thread runOnVirtualThread(Runnable task) {
        return Thread.ofVirtual()
                .name("loom-task-", 1)
                .start(task);
    }

    /**
     * Executes tasks concurrently with virtual threads (thread-per-task executor).
     */
    public static <T> List<T> executeAll(List<Callable<T>> tasks, Duration timeout)
            throws InterruptedException, ExecutionException, TimeoutException {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<T>> futures = executor.invokeAll(tasks, timeout.toMillis(), TimeUnit.MILLISECONDS);
            List<T> results = new ArrayList<>(futures.size());
            for (Future<T> future : futures) {
                if (future.isCancelled()) {
                    throw new TimeoutException("One or more virtual thread tasks timed out");
                }
                results.add(future.get());
            }
            return results;
        }
    }

    /**
     * Structured fan-out / fan-in: coordinates independent network calls concurrently.
     */
    public record DashboardData(String userProfile, List<String> orders, int loyaltyPoints) {}

    public static DashboardData fetchDashboard(
            Callable<String> profileFetcher,
            Callable<List<String>> ordersFetcher,
            Callable<Integer> pointsFetcher
    ) throws ExecutionException, InterruptedException {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            Future<String> profile = executor.submit(profileFetcher);
            Future<List<String>> orders = executor.submit(ordersFetcher);
            Future<Integer> points = executor.submit(pointsFetcher);

            return new DashboardData(profile.get(), orders.get(), points.get());
        }
    }
}
```

### Comparison to GoF Patterns
- **GoF Worker Thread Pool**: In traditional Java, pools like `ThreadPoolExecutor` bounded the number of concurrent OS threads (e.g. 200 threads). With Virtual Threads, pooling is an anti-pattern for I/O tasks. Instead, an ephemeral virtual thread is spawned per task (`Executors.newVirtualThreadPerTaskExecutor()`), maximizing throughput with simple synchronous code.

### When to Use & When NOT to Use

#### When to Use
- High-throughput, I/O-bound server applications (REST APIs, microservices, blocking database access) where thousands of concurrent requests are handled simultaneously.
- Codebases that value synchronous, easy-to-read sequential code and complete stack traces over reactive streams or callback complexity.

#### When NOT to Use
- CPU-intensive computational workloads (e.g. video rendering, cryptography, ML training) where thread count is constrained by physical CPU cores and platform threads are required.
