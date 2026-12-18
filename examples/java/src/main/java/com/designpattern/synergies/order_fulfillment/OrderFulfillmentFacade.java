package com.designpattern.synergies.order_fulfillment;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public class OrderFulfillmentFacade {
    private final OrderEventPublisher publisher = new OrderEventPublisher();
    private final InventoryReservationObserver inventoryObserver = new InventoryReservationObserver();
    private final EmailNotifierObserver emailObserver = new EmailNotifierObserver();
    private final Map<String, Order> orders = new ConcurrentHashMap<>();
    private final Map<String, OrderCommand> commands = new ConcurrentHashMap<>();

    public OrderFulfillmentFacade() {
        publisher.subscribe(inventoryObserver);
        publisher.subscribe(emailObserver);
    }

    /**
     * Method 1 of 2: Places and fulfills an order using Strategy pricing, Decorators,
     * State transitions, Command execution, and Observer notifications.
     */
    public Order placeOrder(Order order, boolean isPremium, double discountRate, double taxRate) {
        if (order == null) {
            throw new IllegalArgumentException("Order cannot be null");
        }

        PricingStrategy strategy = isPremium
                ? new PremiumPricingStrategy()
                : new StandardPricingStrategy();

        if (discountRate > 0.0) {
            strategy = new DiscountDecorator(strategy, discountRate);
        }
        if (taxRate > 0.0) {
            strategy = new TaxDecorator(strategy, taxRate);
        }

        OrderCommand command = new SubmitOrderCommand(order, strategy, publisher);
        command.execute();

        orders.put(order.getId(), order);
        commands.put(order.getId(), command);
        return order;
    }

    public Order placeOrder(Order order) {
        return placeOrder(order, false, 0.0, 0.0);
    }

    /**
     * Method 2 of 2: Cancels an order, rolling back state or cancelling via Command
     * and notifying observers to release inventory and send notifications.
     */
    public boolean cancelOrder(String orderId) {
        Order order = orders.get(orderId);
        if (order == null) {
            throw new IllegalArgumentException("Order not found: " + orderId);
        }

        OrderCommand command = new CancelOrderCommand(order, publisher);
        boolean success = command.execute();
        commands.put(order.getId(), command);
        return success;
    }

    public Order getOrder(String orderId) {
        return orders.get(orderId);
    }

    public OrderCommand getLastCommand(String orderId) {
        return commands.get(orderId);
    }

    public OrderEventPublisher getPublisher() {
        return publisher;
    }

    public InventoryReservationObserver getInventoryObserver() {
        return inventoryObserver;
    }

    public EmailNotifierObserver getEmailObserver() {
        return emailObserver;
    }
}
