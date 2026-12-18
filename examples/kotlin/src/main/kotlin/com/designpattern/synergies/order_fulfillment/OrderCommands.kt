package com.designpattern.synergies.order_fulfillment

interface OrderCommand {
    fun execute(): Boolean
    fun undo(): Boolean
}

class SubmitOrderCommand(
    private val order: Order,
    private val pricingStrategy: PricingStrategy,
    private val publisher: OrderEventPublisher
) : OrderCommand {
    private var previousState: OrderState? = null
    private var executed: Boolean = false

    override fun execute(): Boolean {
        previousState = order.getState()
        val finalPrice = pricingStrategy.calculate(order)
        order.totalPrice = finalPrice
        order.pay()
        publisher.notify(OrderEvent(OrderEventType.ORDER_PLACED, order))
        executed = true
        return true
    }

    override fun undo(): Boolean {
        if (!executed) return false
        order.setState(previousState ?: DraftState)
        publisher.notify(OrderEvent(OrderEventType.ORDER_CANCELLED, order))
        executed = false
        return true
    }
}

class CancelOrderCommand(
    private val order: Order,
    private val publisher: OrderEventPublisher
) : OrderCommand {
    private var previousState: OrderState? = null
    private var executed: Boolean = false

    override fun execute(): Boolean {
        previousState = order.getState()
        order.cancel()
        publisher.notify(OrderEvent(OrderEventType.ORDER_CANCELLED, order))
        executed = true
        return true
    }

    override fun undo(): Boolean {
        if (!executed || previousState == null) return false
        val prev = previousState ?: return false
        order.setState(prev)
        if (prev.status == OrderStatus.PAID) {
            publisher.notify(OrderEvent(OrderEventType.ORDER_PLACED, order))
        }
        executed = false
        return true
    }
}
