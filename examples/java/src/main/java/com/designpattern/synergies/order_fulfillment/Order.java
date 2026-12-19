package com.designpattern.synergies.order_fulfillment;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class Order {
    private final String id;
    private final String customerEmail;
    private final List<OrderItem> items;
    private double totalPrice;
    private OrderState state;

    public Order(String id, String customerEmail, List<OrderItem> items) {
        this.id = id;
        this.customerEmail = customerEmail;
        this.items = new ArrayList<>(items);
        this.totalPrice = 0.0;
        this.state = new DraftState();
    }

    public String getId() {
        return id;
    }

    public String getCustomerEmail() {
        return customerEmail;
    }

    public List<OrderItem> getItems() {
        return Collections.unmodifiableList(items);
    }

    public double getTotalPrice() {
        return totalPrice;
    }

    public void setTotalPrice(double totalPrice) {
        this.totalPrice = Math.round(totalPrice * 100.0) / 100.0;
    }

    public OrderState getState() {
        return state;
    }

    public void setState(OrderState state) {
        this.state = state;
    }

    public OrderStatus getStatus() {
        return state.getStatus();
    }

    public double getSubtotal() {
        double sum = items.stream().mapToDouble(OrderItem::subtotal).sum();
        return Math.round(sum * 100.0) / 100.0;
    }

    public void pay() {
        state.pay(this);
    }

    public void ship() {
        state.ship(this);
    }

    public void cancel() {
        state.cancel(this);
    }
}
