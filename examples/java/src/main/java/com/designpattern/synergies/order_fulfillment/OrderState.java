package com.designpattern.synergies.order_fulfillment;

public interface OrderState {
    OrderStatus getStatus();

    void pay(Order order);

    void ship(Order order);

    void cancel(Order order);
}
