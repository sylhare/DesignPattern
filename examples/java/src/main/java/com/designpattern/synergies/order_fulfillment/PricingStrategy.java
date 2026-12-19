package com.designpattern.synergies.order_fulfillment;

@FunctionalInterface
public interface PricingStrategy {
    double calculate(Order order);
}
