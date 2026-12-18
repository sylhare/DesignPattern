package com.designpattern.synergies.order_fulfillment;

public class DraftState implements OrderState {
    @Override
    public OrderStatus getStatus() {
        return OrderStatus.DRAFT;
    }

    @Override
    public void pay(Order order) {
        order.setState(new PaidState());
    }

    @Override
    public void ship(Order order) {
        throw new IllegalStateException("Cannot ship an order in DRAFT state");
    }

    @Override
    public void cancel(Order order) {
        order.setState(new CancelledState());
    }
}
