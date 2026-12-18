package com.designpattern.architectures.hexagonal;

import java.util.Objects;
import java.util.Optional;

public class OrderService {
    private final OrderRepository orderRepository;
    private final PaymentPort paymentPort;

    public OrderService(OrderRepository orderRepository, PaymentPort paymentPort) {
        this.orderRepository = Objects.requireNonNull(orderRepository, "OrderRepository cannot be null");
        this.paymentPort = Objects.requireNonNull(paymentPort, "PaymentPort cannot be null");
    }

    public Order createOrder(String id, String customerEmail, double amount) {
        if (orderRepository.findById(id).isPresent()) {
            throw new IllegalArgumentException("Order with id " + id + " already exists");
        }
        Order order = new Order(id, customerEmail, amount);
        return orderRepository.save(order);
    }

    public Order processOrderPayment(String orderId) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new IllegalArgumentException("Order not found: " + orderId));

        boolean paymentSuccess = paymentPort.processPayment(order.getId(), order.getAmount());
        if (!paymentSuccess) {
            throw new IllegalStateException("Payment failed for order: " + orderId);
        }

        order.markPaid();
        return orderRepository.save(order);
    }

    public Order cancelOrder(String orderId) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new IllegalArgumentException("Order not found: " + orderId));

        order.cancel();
        return orderRepository.save(order);
    }

    public Optional<Order> getOrder(String orderId) {
        return orderRepository.findById(orderId);
    }
}
