package com.designpattern.synergies.order_fulfillment;

public class PaidState implements OrderState {
    @Override
    public OrderStatus getStatus() {
        return OrderStatus.PAID;
    }

    @Override
    public void pay(Order order) {
        throw new IllegalStateException("Order is already paid");
    }

    @Override
    public void ship(Order order) {
        order.setState(new ShippedState());
    }

    @Override
    public void cancel(Order order) {
        order.setState(new CancelledState());
    }
}
