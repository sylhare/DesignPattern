package com.designpattern.synergies.order_fulfillment;

public class PremiumPricingStrategy implements PricingStrategy {
    private final double discountPercentage;

    public PremiumPricingStrategy() {
        this(0.10);
    }

    public PremiumPricingStrategy(double discountPercentage) {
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
        double discounted = order.getSubtotal() * (1.0 - discountPercentage);
        return Math.round(discounted * 100.0) / 100.0;
    }
}
