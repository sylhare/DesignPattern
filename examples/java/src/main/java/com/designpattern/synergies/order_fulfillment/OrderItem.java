package com.designpattern.synergies.order_fulfillment;

public record OrderItem(String id, String name, double price, int quantity) {
    public OrderItem {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("Item ID cannot be empty");
        }
        if (name == null || name.isBlank()) {
            throw new IllegalArgumentException("Item name cannot be empty");
        }
        if (price < 0.0) {
            throw new IllegalArgumentException("Item price cannot be negative");
        }
        if (quantity <= 0) {
            throw new IllegalArgumentException("Item quantity must be greater than zero");
        }
    }

    public double subtotal() {
        return Math.round(price * quantity * 100.0) / 100.0;
    }
}
