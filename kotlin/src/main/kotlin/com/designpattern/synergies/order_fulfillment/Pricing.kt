package com.designpattern.synergies.order_fulfillment

fun interface PricingStrategy {
    fun calculate(order: Order): Double
}

class StandardPricingStrategy : PricingStrategy {
    override fun calculate(order: Order): Double {
        return Math.round(order.subtotal * 100.0) / 100.0
    }
}

class PremiumPricingStrategy(val discountPercentage: Double = 0.10) : PricingStrategy {
    init {
        require(discountPercentage in 0.0..1.0) { "Discount percentage must be between 0 and 1" }
    }

    override fun calculate(order: Order): Double {
        val discounted = order.subtotal * (1.0 - discountPercentage)
        return Math.round(discounted * 100.0) / 100.0
    }
}

open class PricingDecorator(private val wrapped: PricingStrategy) : PricingStrategy by wrapped

class TaxDecorator(
    private val wrapped: PricingStrategy,
    val taxRate: Double
) : PricingStrategy {
    init {
        require(taxRate >= 0.0) { "Tax rate cannot be negative" }
    }

    override fun calculate(order: Order): Double {
        val base = wrapped.calculate(order)
        val withTax = base * (1.0 + taxRate)
        return Math.round(withTax * 100.0) / 100.0
    }
}

class DiscountDecorator(
    private val wrapped: PricingStrategy,
    val discountPercentage: Double
) : PricingStrategy {
    init {
        require(discountPercentage in 0.0..1.0) { "Discount percentage must be between 0 and 1" }
    }

    override fun calculate(order: Order): Double {
        val base = wrapped.calculate(order)
        val discounted = base * (1.0 - discountPercentage)
        return Math.round(discounted * 100.0) / 100.0
    }
}
