---
id: java
title: Java Modern Patterns
sidebar_label: Java
description: "Modern Java 21 idioms: Record Pattern Matching, Sealed Types, and Virtual Threads (Project Loom)."
---

# Java Modern Patterns

Modern Java (Java 21 LTS) moves beyond class-heavy object-oriented hierarchies.
By combining **Data-Oriented Programming (DOP)** (Records, Sealed Interfaces,
and Pattern Matching) with **Project Loom Virtual Threads**,
Java supports lightweight concurrency and algebraic domain modeling.


## 1. Sealed Types & Record Pattern Matching

### Intent & Problem
Classic Java applications often model domain state using class hierarchies with abstract methods or the GoF Visitor
pattern.
Adding new operations across class hierarchies required modifying every class or adding Visitor double-dispatch
ceremony. Inspecting and extracting fields from payloads also required verbose `instanceof` checks and explicit casting.

In Java 21, **Sealed Interfaces**, **Records**,
and **Pattern Matching for `switch`** allow modeling closed algebraic data types with compile-time exhaustiveness
checking and direct component deconstruction.

### Implementation

> Source: [`examples/java/src/main/java/com/designpattern/patterns/idiomatic/RecordPatternMatching.java`][1]

```java
public sealed interface PaymentMethod permits CreditCard, BankTransfer, Crypto, Cash {}

public record CreditCard(String cardNumber, String holder, int expiryYear) implements PaymentMethod {}
public record BankTransfer(String iban, String bic) implements PaymentMethod {}
public record Crypto(String walletAddress, String network) implements PaymentMethod {}
public record Cash(double amountReceived) implements PaymentMethod {}

// Pattern matching switch with record deconstruction and exhaustiveness checking
public static String formatPayment(PaymentMethod method) {
    return switch (method) {
        case CreditCard(String num, String holder, int year) ->
            "CreditCard ending in " + num.substring(Math.max(0, num.length() - 4))
                + " for " + holder + " (exp: " + year + ")";
        case BankTransfer(String iban, String bic) ->
            "BankTransfer to " + iban + " (BIC: " + bic + ")";
        case Crypto(String addr, String net) ->
            "Crypto on " + net + " to " + addr;
        case Cash(double amount) ->
            String.format(Locale.US, "Cash payment of $%.2f", amount);
    };
}

// Guarded pattern matching using `when` clauses (see full OrderStatus example in source)
// case Placed(String id, double total) when total >= 1000.0 -> ...
```

### Comparison to GoF Patterns
- **GoF Visitor Pattern**: In classic Java, extending operations across domain classes required implementing `accept(Visitor)` and `visit(ConcreteType)`. With sealed hierarchies and pattern matching, new operations are written as simple pure functions with a `switch` expression, without double-dispatch or visitor interfaces.
- **GoF State Pattern**: In GoF, state logic is distributed across mutable state classes. With records and pattern matching, domain states are immutable data snapshots and state transitions are pure expressions.

### When to Use & When NOT to Use

#### When to Use
- Closed domain state hierarchies with compile-time exhaustiveness checking (payments, order statuses, AST nodes, event payloads).
- Data-Oriented Programming (DOP) pipelines where domain models represent pure data and behaviors are externalized into focused functional transformers.

#### When NOT to Use
- Open, extensible framework libraries intended for arbitrary subclassing by external downstream developers.


## 2. Virtual Threads Concurrency (Project Loom)

### Intent & Problem
In traditional Java, a `java.lang.Thread` mapped 1:1 to an operating system (OS) kernel thread.
Because OS threads consume significant memory (~1MB stack) and context switching is costly,
servers were constrained to a few thousand concurrent threads.
Developers were forced into complex reactive programming frameworks (WebFlux, RxJava) to handle high concurrency,
resulting in hard-to-debug "callback hell" and lost stack traces.

**Project Loom** introduces **Virtual Threads**, lightweight user-mode threads managed by the JVM runtime.
Millions of virtual threads can run concurrently using standard blocking I/O APIs.

### Implementation

> Source: [`examples/java/src/main/java/com/designpattern/patterns/idiomatic/VirtualThreadsConcurrency.java`][2]

```java
public record DashboardData(String userProfile, List<String> orders, int loyaltyPoints) {}

// Thread-per-task fan-out / fan-in using Project Loom virtual threads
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

// ... see source for runOnVirtualThread() and executeAll() with timeout handling
```

### Comparison to GoF Patterns
- **GoF Worker Thread Pool**: In traditional Java, pools like `ThreadPoolExecutor` bounded the number of concurrent OS threads (e.g. 200 threads). With Virtual Threads, pooling is an anti-pattern for I/O tasks. Instead, an ephemeral virtual thread is spawned per task (`Executors.newVirtualThreadPerTaskExecutor()`), allowing high concurrency with simple synchronous code.

### When to Use & When NOT to Use

#### When to Use
- High-throughput, I/O-bound server applications (REST APIs, microservices, blocking database access) where thousands of concurrent requests are handled simultaneously.
- Codebases that value synchronous, easy-to-read sequential code and complete stack traces over reactive streams or callback complexity.

#### When NOT to Use
- CPU-intensive computational workloads (e.g. video rendering, cryptography, ML training) where thread count is constrained by physical CPU cores and platform threads are required.


## Further Reading & References

- **Java Language Specs**: [JEP 409: Sealed Classes][3], [JEP 440: Record Patterns][4], [JEP 441: Pattern Matching for `switch`][5].
- **Project Loom**: [JEP 444: Virtual Threads][6].
- **Data-Oriented Programming**: Brian Goetz, [*Data Oriented Programming in Java*][7].
- **Effective Java**: Joshua Bloch, *Effective Java* (3rd Edition).

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/patterns/idiomatic/RecordPatternMatching.java
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/patterns/idiomatic/VirtualThreadsConcurrency.java
[3]: https://openjdk.org/jeps/409
[4]: https://openjdk.org/jeps/440
[5]: https://openjdk.org/jeps/441
[6]: https://openjdk.org/jeps/444
[7]: https://www.infoq.com/articles/data-oriented-programming-java/
