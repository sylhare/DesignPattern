package com.designpattern.synergies.order_fulfillment;

public abstract class PricingDecorator implements PricingStrategy {
    protected final PricingStrategy wrapped;

    protected PricingDecorator(PricingStrategy wrapped) {
        if (wrapped == null) {
            throw new IllegalArgumentException("Wrapped pricing strategy cannot be null");
        }
        this.wrapped = wrapped;
    }
}
