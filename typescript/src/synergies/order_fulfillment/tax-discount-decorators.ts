import { Order } from './order-builder.js';
import { PricingStrategy } from './pricing-strategy.js';

export abstract class PricingDecorator implements PricingStrategy {
  constructor(protected readonly wrapped: PricingStrategy) {}

  abstract calculate(order: Order): number;
}

export class TaxDecorator extends PricingDecorator {
  constructor(wrapped: PricingStrategy, public readonly taxRate: number) {
    super(wrapped);
    if (taxRate < 0) {
      throw new Error('Tax rate cannot be negative');
    }
  }

  calculate(order: Order): number {
    const base = this.wrapped.calculate(order);
    const withTax = base * (1 + this.taxRate);
    return Math.round(withTax * 100) / 100;
  }
}

export class DiscountDecorator extends PricingDecorator {
  constructor(wrapped: PricingStrategy, public readonly discountPercentage: number) {
    super(wrapped);
    if (discountPercentage < 0 || discountPercentage > 1) {
      throw new Error('Discount percentage must be between 0 and 1');
    }
  }

  calculate(order: Order): number {
    const base = this.wrapped.calculate(order);
    const discounted = base * (1 - this.discountPercentage);
    return Math.round(discounted * 100) / 100;
  }
}
