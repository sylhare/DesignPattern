package com.designpattern.synergies.order_fulfillment;

public class StandardPricingStrategy implements PricingStrategy {
    @Override
    public double calculate(Order order) {
        return Math.round(order.getSubtotal() * 100.0) / 100.0;
    }
}
