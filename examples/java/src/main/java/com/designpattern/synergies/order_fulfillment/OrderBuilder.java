package com.designpattern.synergies.order_fulfillment;

import java.util.ArrayList;
import java.util.List;

public class OrderBuilder {
    private String id = "";
    private String customerEmail = "";
    private final List<OrderItem> items = new ArrayList<>();

    public OrderBuilder withId(String id) {
        this.id = id;
        return this;
    }

    public OrderBuilder withCustomerEmail(String customerEmail) {
        this.customerEmail = customerEmail;
        return this;
    }

    public OrderBuilder addItem(OrderItem item) {
        if (item == null) {
            throw new IllegalArgumentException("Item cannot be null");
        }
        this.items.add(item);
        return this;
    }

    public OrderBuilder addItem(String id, String name, double price, int quantity) {
        return addItem(new OrderItem(id, name, price, quantity));
    }

    public Order build() {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("Order ID cannot be empty");
        }
        if (customerEmail == null || !customerEmail.contains("@")) {
            throw new IllegalArgumentException("Invalid customer email: " + customerEmail);
        }
        if (items.isEmpty()) {
            throw new IllegalArgumentException("Order must contain at least one item");
        }
        return new Order(id, customerEmail, items);
    }
}
