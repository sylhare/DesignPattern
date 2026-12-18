package com.designpattern.synergies.order_fulfillment;

public class ShippedState implements OrderState {
    @Override
    public OrderStatus getStatus() {
        return OrderStatus.SHIPPED;
    }

    @Override
    public void pay(Order order) {
        throw new IllegalStateException("Cannot pay an order that has already been shipped");
    }

    @Override
    public void ship(Order order) {
        throw new IllegalStateException("Order is already shipped");
    }

    @Override
    public void cancel(Order order) {
        throw new IllegalStateException("Cannot cancel an order that has already been shipped");
    }
}
