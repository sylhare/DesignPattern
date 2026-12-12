package com.designpattern.architectures.hexagonal;

import java.util.Objects;
import java.util.regex.Pattern;

public class Order {
    public enum OrderStatus {
        PENDING,
        PAID,
        CANCELLED
    }

    private static final Pattern EMAIL_PATTERN = Pattern.compile("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+$");

    private final String id;
    private final String customerEmail;
    private final double amount;
    private OrderStatus status;

    public Order(String id, String customerEmail, double amount) {
        this(id, customerEmail, amount, OrderStatus.PENDING);
    }

    public Order(String id, String customerEmail, double amount, OrderStatus status) {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("Order ID cannot be empty");
        }
        if (customerEmail == null || !EMAIL_PATTERN.matcher(customerEmail.trim()).matches()) {
            throw new IllegalArgumentException("Invalid customer email: " + customerEmail);
        }
        if (amount <= 0) {
            throw new IllegalArgumentException("Order amount must be greater than zero");
        }

        this.id = id.trim();
        this.customerEmail = customerEmail.trim().toLowerCase();
        this.amount = amount;
        this.status = Objects.requireNonNull(status, "Status cannot be null");
    }

    public String getId() {
        return id;
    }

    public String getCustomerEmail() {
        return customerEmail;
    }

    public double getAmount() {
        return amount;
    }

    public OrderStatus getStatus() {
        return status;
    }

    public void markPaid() {
        if (status == OrderStatus.PAID) {
            throw new IllegalStateException("Order is already paid");
        }
        if (status == OrderStatus.CANCELLED) {
            throw new IllegalStateException("Cannot pay for a cancelled order");
        }
        this.status = OrderStatus.PAID;
    }

    public void cancel() {
        if (status == OrderStatus.PAID) {
            throw new IllegalStateException("Cannot cancel an order that has already been paid");
        }
        this.status = OrderStatus.CANCELLED;
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Order order = (Order) o;
        return Objects.equals(id, order.id);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);
    }
}
