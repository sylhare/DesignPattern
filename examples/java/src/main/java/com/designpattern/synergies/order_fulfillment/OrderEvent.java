package com.designpattern.synergies.order_fulfillment;

import java.time.Instant;

public record OrderEvent(OrderEventType type, Order order, Instant timestamp) {
    public OrderEvent(OrderEventType type, Order order) {
        this(type, order, Instant.now());
    }
}
