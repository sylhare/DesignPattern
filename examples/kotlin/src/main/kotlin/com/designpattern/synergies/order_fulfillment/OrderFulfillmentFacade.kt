package com.designpattern.synergies.order_fulfillment

import java.util.concurrent.ConcurrentHashMap

data class FulfillmentOptions(
    val isPremium: Boolean = false,
    val discountRate: Double = 0.0,
    val taxRate: Double = 0.0
)

class OrderFulfillmentFacade {
    val publisher: OrderEventPublisher = OrderEventPublisher()
    val inventoryObserver: InventoryReservationObserver = InventoryReservationObserver()
    val emailObserver: EmailNotifierObserver = EmailNotifierObserver()

    private val orders = ConcurrentHashMap<String, Order>()
    private val commands = ConcurrentHashMap<String, OrderCommand>()

    init {
        publisher.subscribe(inventoryObserver)
        publisher.subscribe(emailObserver)
    }

    /**
     * Method 1 of 2: Places and fulfills an order through the synergy engine.
     */
    fun placeOrder(order: Order, options: FulfillmentOptions = FulfillmentOptions()): Order {
        var strategy: PricingStrategy = if (options.isPremium) {
            PremiumPricingStrategy()
        } else {
            StandardPricingStrategy()
        }

        if (options.discountRate > 0.0) {
            strategy = DiscountDecorator(strategy, options.discountRate)
        }
        if (options.taxRate > 0.0) {
            strategy = TaxDecorator(strategy, options.taxRate)
        }

        val command = SubmitOrderCommand(order, strategy, publisher)
        command.execute()

        orders[order.id] = order
        commands[order.id] = command
        return order
    }

    /**
     * Method 2 of 2: Cancels an order, rolling back or marking cancelled.
     */
    fun cancelOrder(orderId: String): Boolean {
        val order = orders[orderId] ?: error("Order not found: $orderId")
        val command = CancelOrderCommand(order, publisher)
        val success = command.execute()
        commands[order.id] = command
        return success
    }

    fun getOrder(orderId: String): Order? = orders[orderId]

    fun getLastCommand(orderId: String): OrderCommand? = commands[orderId]
}
