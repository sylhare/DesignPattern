package com.designpattern.synergies.order_fulfillment;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

public class OrderEventPublisher {
    private final List<OrderObserver> observers = new CopyOnWriteArrayList<>();

    public void subscribe(OrderObserver observer) {
        if (observer != null && !observers.contains(observer)) {
            observers.add(observer);
        }
    }

    public void unsubscribe(OrderObserver observer) {
        observers.remove(observer);
    }

    public void notify(OrderEvent event) {
        for (OrderObserver observer : observers) {
            observer.onEvent(event);
        }
    }
}
