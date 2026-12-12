package com.designpattern.architectures;

import com.designpattern.architectures.hexagonal.InMemoryOrderRepository;
import com.designpattern.architectures.hexagonal.Order;
import com.designpattern.architectures.hexagonal.OrderService;
import com.designpattern.architectures.hexagonal.PaymentPort;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class HexagonalArchitectureTest {

    private InMemoryOrderRepository orderRepository;
    private MockPaymentAdapter paymentPort;
    private OrderService orderService;

    static class MockPaymentAdapter implements PaymentPort {
        boolean shouldSucceed = true;
        final List<String> processedOrderIds = new ArrayList<>();

        @Override
        public boolean processPayment(String orderId, double amount) {
            if (shouldSucceed) {
                processedOrderIds.add(orderId);
                return true;
            }
            return false;
        }
    }

    @BeforeEach
    void setUp() {
        orderRepository = new InMemoryOrderRepository();
        paymentPort = new MockPaymentAdapter();
        orderService = new OrderService(orderRepository, paymentPort);
    }

    @Test
    @DisplayName("Successfully creates and stores order via application service")
    void shouldCreateOrderSuccessfully() {
        Order order = orderService.createOrder("ord-1", "user@example.com", 120.50);

        assertThat(order.getId()).isEqualTo("ord-1");
        assertThat(order.getCustomerEmail()).isEqualTo("user@example.com");
        assertThat(order.getAmount()).isEqualTo(120.50);
        assertThat(order.getStatus()).isEqualTo(Order.OrderStatus.PENDING);

        Optional<Order> saved = orderRepository.findById("ord-1");
        assertThat(saved).isPresent();
        assertThat(saved.get().getCustomerEmail()).isEqualTo("user@example.com");
    }

    @Test
    @DisplayName("Rejects duplicate order ID creation")
    void shouldRejectDuplicateOrderId() {
        orderService.createOrder("ord-1", "user1@example.com", 50.0);

        assertThatThrownBy(() -> orderService.createOrder("ord-1", "user2@example.com", 75.0))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("already exists");
    }

    @Test
    @DisplayName("Processes payment successfully and updates order status")
    void shouldProcessPaymentSuccessfully() {
        orderService.createOrder("ord-2", "buyer@example.com", 89.99);

        Order paidOrder = orderService.processOrderPayment("ord-2");

        assertThat(paidOrder.getStatus()).isEqualTo(Order.OrderStatus.PAID);
        assertThat(paymentPort.processedOrderIds).containsExactly("ord-2");

        Order persisted = orderRepository.findById("ord-2").orElseThrow();
        assertThat(persisted.getStatus()).isEqualTo(Order.OrderStatus.PAID);
    }

    @Test
    @DisplayName("Handles payment failure without marking order as paid")
    void shouldHandlePaymentFailure() {
        orderService.createOrder("ord-3", "buyer@example.com", 45.00);
        paymentPort.shouldSucceed = false;

        assertThatThrownBy(() -> orderService.processOrderPayment("ord-3"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Payment failed");

        Order persisted = orderRepository.findById("ord-3").orElseThrow();
        assertThat(persisted.getStatus()).isEqualTo(Order.OrderStatus.PENDING);
    }

    @Test
    @DisplayName("Cancels a pending order")
    void shouldCancelPendingOrder() {
        orderService.createOrder("ord-4", "buyer@example.com", 30.0);

        Order cancelled = orderService.cancelOrder("ord-4");
        assertThat(cancelled.getStatus()).isEqualTo(Order.OrderStatus.CANCELLED);

        assertThatThrownBy(() -> orderService.processOrderPayment("ord-4"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Cannot pay for a cancelled order");
    }

    @Test
    @DisplayName("Validates domain invariants in Order entity")
    void shouldValidateDomainInvariants() {
        assertThatThrownBy(() -> new Order("", "user@example.com", 10.0))
                .isInstanceOf(IllegalArgumentException.class);

        assertThatThrownBy(() -> new Order("ord-5", "invalid-email", 10.0))
                .isInstanceOf(IllegalArgumentException.class);

        assertThatThrownBy(() -> new Order("ord-5", "user@example.com", 0.0))
                .isInstanceOf(IllegalArgumentException.class);

        assertThatThrownBy(() -> new Order("ord-5", "user@example.com", -5.0))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
