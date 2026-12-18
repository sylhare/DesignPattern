package com.designpattern.patterns.idiomatic;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.assertj.core.api.Assertions.assertThat;

class IdiomaticJavaTest {

    @Nested
    @DisplayName("Java 21 Record Pattern Matching")
    class RecordPatternMatchingTests {

        @Test
        void formatsPaymentMethodsWithRecordDeconstruction() {
            var cc = new RecordPatternMatching.CreditCard("1234567890123456", "Alice", 2028);
            var bank = new RecordPatternMatching.BankTransfer("DE1234567890", "DEUTDEDD");
            var crypto = new RecordPatternMatching.Crypto("0xabc123", "Ethereum");
            var cash = new RecordPatternMatching.Cash(150.0);

            assertThat(RecordPatternMatching.formatPayment(cc))
                    .isEqualTo("CreditCard ending in 3456 for Alice (exp: 2028)");
            assertThat(RecordPatternMatching.formatPayment(bank))
                    .isEqualTo("BankTransfer to DE1234567890 (BIC: DEUTDEDD)");
            assertThat(RecordPatternMatching.formatPayment(crypto))
                    .isEqualTo("Crypto on Ethereum to 0xabc123");
            assertThat(RecordPatternMatching.formatPayment(cash))
                    .isEqualTo("Cash payment of $150.00");
        }

        @Test
        void describesOrderStatusWithGuardedPatternMatching() {
            var highValue = new RecordPatternMatching.Placed("ORD-1", 1500.0);
            var regularValue = new RecordPatternMatching.Placed("ORD-2", 250.0);
            var shipped = new RecordPatternMatching.Shipped("ORD-3", "TRK999", "DHL");
            var delivered = new RecordPatternMatching.Delivered("ORD-4", 1700000000L);
            var cancelled = new RecordPatternMatching.Cancelled("ORD-5", "Customer request");

            assertThat(RecordPatternMatching.describeOrderStatus(highValue))
                    .isEqualTo("High-value order ORD-1 placed ($1500.0)");
            assertThat(RecordPatternMatching.describeOrderStatus(regularValue))
                    .isEqualTo("Standard order ORD-2 placed ($250.0)");
            assertThat(RecordPatternMatching.describeOrderStatus(shipped))
                    .isEqualTo("Order ORD-3 shipped via DHL [TRK999]");
            assertThat(RecordPatternMatching.describeOrderStatus(delivered))
                    .isEqualTo("Order ORD-4 delivered at 1700000000");
            assertThat(RecordPatternMatching.describeOrderStatus(cancelled))
                    .isEqualTo("Order ORD-5 cancelled: Customer request");
        }

        @Test
        void calculatesTransactionFeesAccurately() {
            var cc = new RecordPatternMatching.CreditCard("1111222233334444", "Bob", 2027);
            var crypto = new RecordPatternMatching.Crypto("0xdef", "Ethereum");
            var cash = new RecordPatternMatching.Cash(50.0);

            assertThat(RecordPatternMatching.calculateTransactionFee(cc, 100.0)).isEqualTo(2.5);
            assertThat(RecordPatternMatching.calculateTransactionFee(crypto, 100.0)).isEqualTo(5.0);
            assertThat(RecordPatternMatching.calculateTransactionFee(cash, 100.0)).isEqualTo(0.0);
        }
    }

    @Nested
    @DisplayName("Java 21 Virtual Threads Concurrency")
    class VirtualThreadsConcurrencyTests {

        @Test
        void runsOnVirtualThreadIdentifiesThreadType() throws InterruptedException {
            AtomicBoolean wasVirtual = new AtomicBoolean(false);
            Thread vt = VirtualThreadsConcurrency.runOnVirtualThread(() -> {
                wasVirtual.set(VirtualThreadsConcurrency.isVirtualThread());
            });
            vt.join();

            assertThat(wasVirtual.get()).isTrue();
        }

        @Test
        void executesBatchConcurrentlyWithVirtualThreads() throws Exception {
            List<Callable<String>> tasks = List.of(
                    () -> { Thread.sleep(Duration.ofMillis(20)); return "Task A"; },
                    () -> { Thread.sleep(Duration.ofMillis(10)); return "Task B"; },
                    () -> { Thread.sleep(Duration.ofMillis(15)); return "Task C"; }
            );

            List<String> results = VirtualThreadsConcurrency.executeAll(tasks, Duration.ofSeconds(2));
            assertThat(results).containsExactly("Task A", "Task B", "Task C");
        }

        @Test
        void gathersDashboardDataConcurrently() throws ExecutionException, InterruptedException {
            VirtualThreadsConcurrency.DashboardData data = VirtualThreadsConcurrency.fetchDashboard(
                    () -> { Thread.sleep(Duration.ofMillis(10)); return "Profile: Alice"; },
                    () -> { Thread.sleep(Duration.ofMillis(15)); return List.of("ORD-1", "ORD-2"); },
                    () -> { Thread.sleep(Duration.ofMillis(5)); return 420; }
            );

            assertThat(data.userProfile()).isEqualTo("Profile: Alice");
            assertThat(data.orders()).containsExactly("ORD-1", "ORD-2");
            assertThat(data.loyaltyPoints()).isEqualTo(420);
        }

        @Test
        void handlesMassiveVirtualThreadWorkloadWithoutExhaustion() throws InterruptedException {
            int count = VirtualThreadsConcurrency.executeMassiveVirtualTasks(1000);
            assertThat(count).isEqualTo(1000);
        }
    }
}
