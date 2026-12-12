package com.designpattern.synergies.order_fulfillment;

public class TaxDecorator extends PricingDecorator {
    private final double taxRate;

    public TaxDecorator(PricingStrategy wrapped, double taxRate) {
        super(wrapped);
        if (taxRate < 0.0) {
            throw new IllegalArgumentException("Tax rate cannot be negative");
        }
        this.taxRate = taxRate;
    }

    public double getTaxRate() {
        return taxRate;
    }

    @Override
    public double calculate(Order order) {
        double base = wrapped.calculate(order);
        double withTax = base * (1.0 + taxRate);
        return Math.round(withTax * 100.0) / 100.0;
    }
}
