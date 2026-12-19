export interface ShippingStrategy {
  calculate(weightKg: number): number;
}

export class StandardShippingStrategy implements ShippingStrategy {
  calculate(weightKg: number): number {
    return Math.max(5.0, weightKg * 1.5);
  }
}

export class ExpressShippingStrategy implements ShippingStrategy {
  calculate(weightKg: number): number {
    return Math.max(10.0, weightKg * 3.0);
  }
}

export class OvernightShippingStrategy implements ShippingStrategy {
  calculate(weightKg: number): number {
    return Math.max(25.0, weightKg * 7.5);
  }
}

export class ShippingCostCalculator {
  constructor(private strategy: ShippingStrategy) {}

  setStrategy(strategy: ShippingStrategy): void {
    this.strategy = strategy;
  }

  calculateCost(weightKg: number): number {
    return this.strategy.calculate(weightKg);
  }
}
