package com.designpattern.synergies.order_fulfillment

import java.time.Instant
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CopyOnWriteArrayList

enum class OrderEventType {
    ORDER_PLACED,
    ORDER_CANCELLED
}

data class OrderEvent(
    val type: OrderEventType,
    val order: Order,
    val timestamp: Instant = Instant.now()
)

fun interface OrderObserver {
    fun onEvent(event: OrderEvent)
}

class OrderEventPublisher {
    private val observers = CopyOnWriteArrayList<OrderObserver>()

    fun subscribe(observer: OrderObserver) {
        if (!observers.contains(observer)) {
            observers.add(observer)
        }
    }

    fun unsubscribe(observer: OrderObserver) {
        observers.remove(observer)
    }

    fun notify(event: OrderEvent) {
        for (observer in observers) {
            observer.onEvent(event)
        }
    }
}

class InventoryReservationObserver : OrderObserver {
    private val reservations = ConcurrentHashMap<String, Int>()
    private val reservedOrders = ConcurrentHashMap.newKeySet<String>()

    override fun onEvent(event: OrderEvent) {
        when (event.type) {
            OrderEventType.ORDER_PLACED -> {
                if (reservedOrders.add(event.order.id)) {
                    for (item in event.order.items) {
                        reservations.merge(item.id, item.quantity, Integer::sum)
                    }
                }
            }
            OrderEventType.ORDER_CANCELLED -> {
                if (reservedOrders.remove(event.order.id)) {
                    for (item in event.order.items) {
                        reservations.computeIfPresent(item.id) { _, current ->
                            maxOf(0, current - item.quantity)
                        }
                    }
                }
            }
        }
    }

    fun isOrderReserved(orderId: String): Boolean = reservedOrders.contains(orderId)

    fun getReservedQuantity(itemId: String): Int = reservations.getOrDefault(itemId, 0)
}

data class SentEmail(
    val to: String,
    val subject: String,
    val body: String
)

class EmailNotifierObserver : OrderObserver {
    private val sentEmails = CopyOnWriteArrayList<SentEmail>()

    override fun onEvent(event: OrderEvent) {
        when (event.type) {
            OrderEventType.ORDER_PLACED -> {
                sentEmails.add(
                    SentEmail(
                        to = event.order.customerEmail,
                        subject = "Order ${event.order.id} Confirmation",
                        body = "Your order for $${String.format(java.util.Locale.US, "%.2f", event.order.totalPrice)} has been confirmed."
                    )
                )
            }
            OrderEventType.ORDER_CANCELLED -> {
                sentEmails.add(
                    SentEmail(
                        to = event.order.customerEmail,
                        subject = "Order ${event.order.id} Cancellation",
                        body = "Your order ${event.order.id} has been cancelled."
                    )
                )
            }
        }
    }

    fun getSentEmails(): List<SentEmail> = sentEmails.toList()

    fun getEmailsFor(email: String): List<SentEmail> = sentEmails.filter { it.to == email }
}
