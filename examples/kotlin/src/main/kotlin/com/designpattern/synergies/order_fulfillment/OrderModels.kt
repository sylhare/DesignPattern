package com.designpattern.synergies.order_fulfillment

data class OrderItem(
    val id: String,
    val name: String,
    val price: Double,
    val quantity: Int
) {
    init {
        require(id.isNotBlank()) { "Item ID cannot be empty" }
        require(name.isNotBlank()) { "Item name cannot be empty" }
        require(price >= 0.0) { "Item price cannot be negative" }
        require(quantity > 0) { "Item quantity must be greater than zero" }
    }

    val subtotal: Double
        get() = Math.round(price * quantity * 100.0) / 100.0
}

class Order(
    val id: String,
    val customerEmail: String,
    items: List<OrderItem>
) : OrderStateContext {
    val items: List<OrderItem> = items.toList()
    var totalPrice: Double = 0.0
        set(value) {
            field = Math.round(value * 100.0) / 100.0
        }

    private var state: OrderState = DraftState

    val status: OrderStatus
        get() = state.status

    val subtotal: Double
        get() = Math.round(items.sumOf { it.price * it.quantity } * 100.0) / 100.0

    override fun setState(state: OrderState) {
        this.state = state
    }

    override fun getState(): OrderState = state

    fun pay() = state.pay(this)

    fun ship() = state.ship(this)

    fun cancel() = state.cancel(this)
}

class OrderBuilder {
    private var id: String = ""
    private var customerEmail: String = ""
    private val items: MutableList<OrderItem> = mutableListOf()

    fun withId(id: String): OrderBuilder = apply {
        this.id = id
    }

    fun withCustomerEmail(email: String): OrderBuilder = apply {
        this.customerEmail = email
    }

    fun addItem(item: OrderItem): OrderBuilder = apply {
        this.items.add(item)
    }

    fun addItem(id: String, name: String, price: Double, quantity: Int = 1): OrderBuilder = apply {
        this.items.add(OrderItem(id, name, price, quantity))
    }

    fun build(): Order {
        require(id.isNotBlank()) { "Order ID cannot be empty" }
        require(customerEmail.contains("@")) { "Invalid customer email: $customerEmail" }
        require(items.isNotEmpty()) { "Order must contain at least one item" }
        return Order(id, customerEmail, items)
    }
}
