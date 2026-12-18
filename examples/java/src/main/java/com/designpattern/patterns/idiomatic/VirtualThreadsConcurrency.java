package com.designpattern.patterns.idiomatic;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

/**
 * Idiomatic Java 21 Concurrency with Project Loom Virtual Threads.
 * Demonstrates lightweight thread creation, ExecutorService with virtual threads,
 * and structured fan-out/fan-in coordination.
 */
public class VirtualThreadsConcurrency {

    /**
     * Executes a runnable on a dedicated virtual thread.
     */
    public static Thread runOnVirtualThread(Runnable task) {
        return Thread.ofVirtual()
                .name("loom-task-", 1)
                .start(task);
    }

    /**
     * Checks if the currently running thread is a virtual thread.
     */
    public static boolean isVirtualThread() {
        return Thread.currentThread().isVirtual();
    }

    /**
     * Executes a batch of tasks concurrently using virtual threads (one thread per task),
     * collecting all results with bounded timeout (structured task scope emulation via try-with-resources).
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
     * Structured fan-out / fan-in pattern:
     * Gathers user dashboard data by executing independent network/IO tasks concurrently.
     */
    public record DashboardData(String userProfile, List<String> orders, int loyaltyPoints) {}

    public static DashboardData fetchDashboard(
            Callable<String> profileFetcher,
            Callable<List<String>> ordersFetcher,
            Callable<Integer> pointsFetcher
    ) throws ExecutionException, InterruptedException {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            Future<String> profileFuture = executor.submit(profileFetcher);
            Future<List<String>> ordersFuture = executor.submit(ordersFetcher);
            Future<Integer> pointsFuture = executor.submit(pointsFetcher);

            return new DashboardData(
                    profileFuture.get(),
                    ordersFuture.get(),
                    pointsFuture.get()
            );
        }
    }

    /**
     * Executes N lightweight virtual tasks to demonstrate throughput and lightweight footprint.
     */
    public static int executeMassiveVirtualTasks(int taskCount) throws InterruptedException {
        CountDownLatch latch = new CountDownLatch(taskCount);
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < taskCount; i++) {
                executor.submit(() -> {
                    try {
                        Thread.sleep(Duration.ofMillis(1));
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    } finally {
                        latch.countDown();
                    }
                });
            }
            boolean finished = latch.await(10, TimeUnit.SECONDS);
            if (!finished) {
                throw new IllegalStateException("Massive virtual tasks did not complete in time");
            }
            return taskCount;
        }
    }
}
