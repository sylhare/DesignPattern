package com.designpattern.synergies.order_fulfillment;

public class CancelOrderCommand implements OrderCommand {
    private final Order order;
    private final OrderEventPublisher publisher;
    private OrderState previousState;
    private boolean executed;

    public CancelOrderCommand(Order order, OrderEventPublisher publisher) {
        this.order = order;
        this.publisher = publisher;
    }

    @Override
    public boolean execute() {
        this.previousState = order.getState();
        order.cancel();
        publisher.notify(new OrderEvent(OrderEventType.ORDER_CANCELLED, order));
        this.executed = true;
        return true;
    }

    @Override
    public boolean undo() {
        if (!executed || previousState == null) {
            return false;
        }
        order.setState(previousState);
        if (previousState.getStatus() == OrderStatus.PAID) {
            publisher.notify(new OrderEvent(OrderEventType.ORDER_PLACED, order));
        }
        this.executed = false;
        return true;
    }
}
