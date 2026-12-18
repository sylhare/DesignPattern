package com.designpattern.synergies.order_fulfillment;

public class SubmitOrderCommand implements OrderCommand {
    private final Order order;
    private final PricingStrategy pricingStrategy;
    private final OrderEventPublisher publisher;
    private OrderState previousState;
    private boolean executed;

    public SubmitOrderCommand(Order order, PricingStrategy pricingStrategy, OrderEventPublisher publisher) {
        this.order = order;
        this.pricingStrategy = pricingStrategy;
        this.publisher = publisher;
    }

    @Override
    public boolean execute() {
        this.previousState = order.getState();
        double finalPrice = pricingStrategy.calculate(order);
        order.setTotalPrice(finalPrice);
        order.pay();
        publisher.notify(new OrderEvent(OrderEventType.ORDER_PLACED, order));
        this.executed = true;
        return true;
    }

    @Override
    public boolean undo() {
        if (!executed) {
            return false;
        }
        order.setState(previousState != null ? previousState : new DraftState());
        publisher.notify(new OrderEvent(OrderEventType.ORDER_CANCELLED, order));
        this.executed = false;
        return true;
    }
}
