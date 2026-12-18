export interface PaymentProcessor {
  pay(amountInDollars: number): string;
}

export class LegacyStripeService {
  charge(amountInCents: number): string {
    return `Charged ${amountInCents} cents via LegacyStripeService`;
  }
}

export class StripePaymentAdapter implements PaymentProcessor {
  constructor(private readonly stripeService: LegacyStripeService) {}

  pay(amountInDollars: number): string {
    const cents = Math.round(amountInDollars * 100);
    return this.stripeService.charge(cents);
  }
}
