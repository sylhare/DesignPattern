package com.designpattern.synergies.order_fulfillment;

public class DiscountDecorator extends PricingDecorator {
    private final double discountPercentage;

    public DiscountDecorator(PricingStrategy wrapped, double discountPercentage) {
        super(wrapped);
        if (discountPercentage < 0.0 || discountPercentage > 1.0) {
            throw new IllegalArgumentException("Discount percentage must be between 0 and 1");
        }
        this.discountPercentage = discountPercentage;
    }

    public double getDiscountPercentage() {
        return discountPercentage;
    }

    @Override
    public double calculate(Order order) {
        double base = wrapped.calculate(order);
        double discounted = base * (1.0 - discountPercentage);
        return Math.round(discounted * 100.0) / 100.0;
    }
}
