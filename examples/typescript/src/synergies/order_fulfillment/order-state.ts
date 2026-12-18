export type OrderStatus = 'DRAFT' | 'PAID' | 'SHIPPED' | 'CANCELLED';

export interface OrderContext {
  setState(state: OrderState): void;
  getState(): OrderState;
}

export interface OrderState {
  readonly status: OrderStatus;
  pay(context: OrderContext): void;
  ship(context: OrderContext): void;
  cancel(context: OrderContext): void;
}

export class DraftState implements OrderState {
  public readonly status: OrderStatus = 'DRAFT';

  pay(context: OrderContext): void {
    context.setState(new PaidState());
  }

  ship(_context: OrderContext): void {
    throw new Error('Cannot ship an order in DRAFT state');
  }

  cancel(context: OrderContext): void {
    context.setState(new CancelledState());
  }
}

export class PaidState implements OrderState {
  public readonly status: OrderStatus = 'PAID';

  pay(_context: OrderContext): void {
    throw new Error('Order is already paid');
  }

  ship(context: OrderContext): void {
    context.setState(new ShippedState());
  }

  cancel(context: OrderContext): void {
    context.setState(new CancelledState());
  }
}

export class ShippedState implements OrderState {
  public readonly status: OrderStatus = 'SHIPPED';

  pay(_context: OrderContext): void {
    throw new Error('Cannot pay an order that has already been shipped');
  }

  ship(_context: OrderContext): void {
    throw new Error('Order is already shipped');
  }

  cancel(_context: OrderContext): void {
    throw new Error('Cannot cancel an order that has already been shipped');
  }
}

export class CancelledState implements OrderState {
  public readonly status: OrderStatus = 'CANCELLED';

  pay(_context: OrderContext): void {
    throw new Error('Cannot pay a cancelled order');
  }

  ship(_context: OrderContext): void {
    throw new Error('Cannot ship a cancelled order');
  }

  cancel(_context: OrderContext): void {
    throw new Error('Order is already cancelled');
  }
}
