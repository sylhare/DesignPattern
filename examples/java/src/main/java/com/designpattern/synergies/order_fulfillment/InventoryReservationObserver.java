package com.designpattern.synergies.order_fulfillment;

import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

public class InventoryReservationObserver implements OrderObserver {
    private final Map<String, Integer> reservations = new ConcurrentHashMap<>();
    private final Set<String> reservedOrders = ConcurrentHashMap.newKeySet();

    @Override
    public void onEvent(OrderEvent event) {
        if (event.type() == OrderEventType.ORDER_PLACED) {
            if (reservedOrders.add(event.order().getId())) {
                for (OrderItem item : event.order().getItems()) {
                    reservations.merge(item.id(), item.quantity(), Integer::sum);
                }
            }
        } else if (event.type() == OrderEventType.ORDER_CANCELLED) {
            if (reservedOrders.remove(event.order().getId())) {
                for (OrderItem item : event.order().getItems()) {
                    reservations.computeIfPresent(item.id(), (k, v) -> Math.max(0, v - item.quantity()));
                }
            }
        }
    }

    public boolean isOrderReserved(String orderId) {
        return reservedOrders.contains(orderId);
    }

    public int getReservedQuantity(String itemId) {
        return reservations.getOrDefault(itemId, 0);
    }
}
