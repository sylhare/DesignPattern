import { Order } from './order-builder.js';

export interface PricingStrategy {
  calculate(order: Order): number;
}

export class StandardPricingStrategy implements PricingStrategy {
  calculate(order: Order): number {
    return Math.round(order.subtotal * 100) / 100;
  }
}

export class PremiumPricingStrategy implements PricingStrategy {
  constructor(public readonly discountPercentage: number = 0.10) {
    if (discountPercentage < 0 || discountPercentage > 1) {
      throw new Error('Discount percentage must be between 0 and 1');
    }
  }

  calculate(order: Order): number {
    const raw = order.subtotal * (1 - this.discountPercentage);
    return Math.round(raw * 100) / 100;
  }
}
