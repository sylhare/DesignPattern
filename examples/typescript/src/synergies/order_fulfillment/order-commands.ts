import { Order } from './order-builder.js';
import { PricingStrategy } from './pricing-strategy.js';
import { OrderEventPublisher } from './order-events.js';
import { DraftState, OrderState } from './order-state.js';

export interface OrderCommand {
  execute(): boolean;
  undo(): boolean;
}

export class SubmitOrderCommand implements OrderCommand {
  private executed: boolean = false;
  private previousState?: OrderState;

  constructor(
    private readonly order: Order,
    private readonly pricingStrategy: PricingStrategy,
    private readonly publisher: OrderEventPublisher
  ) {}

  execute(): boolean {
    this.previousState = this.order.getState();
    const finalPrice = this.pricingStrategy.calculate(this.order);
    this.order.totalPrice = finalPrice;
    this.order.pay();
    this.publisher.notify({
      type: 'ORDER_PLACED',
      order: this.order,
      timestamp: new Date(),
    });
    this.executed = true;
    return true;
  }

  undo(): boolean {
    if (!this.executed) {
      return false;
    }
    this.order.setState(this.previousState ?? new DraftState());
    this.publisher.notify({
      type: 'ORDER_CANCELLED',
      order: this.order,
      timestamp: new Date(),
    });
    this.executed = false;
    return true;
  }
}

export class CancelOrderCommand implements OrderCommand {
  private executed: boolean = false;
  private previousState?: OrderState;

  constructor(
    private readonly order: Order,
    private readonly publisher: OrderEventPublisher
  ) {}

  execute(): boolean {
    this.previousState = this.order.getState();
    this.order.cancel();
    this.publisher.notify({
      type: 'ORDER_CANCELLED',
      order: this.order,
      timestamp: new Date(),
    });
    this.executed = true;
    return true;
  }

  undo(): boolean {
    if (!this.executed || !this.previousState) {
      return false;
    }
    this.order.setState(this.previousState);
    if (this.previousState.status === 'PAID') {
      this.publisher.notify({
        type: 'ORDER_PLACED',
        order: this.order,
        timestamp: new Date(),
      });
    }
    this.executed = false;
    return true;
  }
}
