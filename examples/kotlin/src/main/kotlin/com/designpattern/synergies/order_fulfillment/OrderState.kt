package com.designpattern.synergies.order_fulfillment

enum class OrderStatus {
    DRAFT,
    PAID,
    SHIPPED,
    CANCELLED
}

interface OrderStateContext {
    fun setState(state: OrderState)
    fun getState(): OrderState
}

sealed interface OrderState {
    val status: OrderStatus

    fun pay(context: OrderStateContext)
    fun ship(context: OrderStateContext)
    fun cancel(context: OrderStateContext)
}

data object DraftState : OrderState {
    override val status: OrderStatus = OrderStatus.DRAFT

    override fun pay(context: OrderStateContext) {
        context.setState(PaidState)
    }

    override fun ship(context: OrderStateContext) {
        error("Cannot ship an order in DRAFT state")
    }

    override fun cancel(context: OrderStateContext) {
        context.setState(CancelledState)
    }
}

data object PaidState : OrderState {
    override val status: OrderStatus = OrderStatus.PAID

    override fun pay(context: OrderStateContext) {
        error("Order is already paid")
    }

    override fun ship(context: OrderStateContext) {
        context.setState(ShippedState)
    }

    override fun cancel(context: OrderStateContext) {
        context.setState(CancelledState)
    }
}

data object ShippedState : OrderState {
    override val status: OrderStatus = OrderStatus.SHIPPED

    override fun pay(context: OrderStateContext) {
        error("Cannot pay an order that has already been shipped")
    }

    override fun ship(context: OrderStateContext) {
        error("Order is already shipped")
    }

    override fun cancel(context: OrderStateContext) {
        error("Cannot cancel an order that has already been shipped")
    }
}

data object CancelledState : OrderState {
    override val status: OrderStatus = OrderStatus.CANCELLED

    override fun pay(context: OrderStateContext) {
        error("Cannot pay a cancelled order")
    }

    override fun ship(context: OrderStateContext) {
        error("Cannot ship a cancelled order")
    }

    override fun cancel(context: OrderStateContext) {
        error("Order is already cancelled")
    }
}
