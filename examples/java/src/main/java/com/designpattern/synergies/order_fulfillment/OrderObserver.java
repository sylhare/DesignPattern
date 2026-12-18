package com.designpattern.synergies.order_fulfillment;

@FunctionalInterface
public interface OrderObserver {
    void onEvent(OrderEvent event);
}
