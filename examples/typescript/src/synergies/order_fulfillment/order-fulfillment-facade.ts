import { Order } from './order-builder.js';
import {
  PricingStrategy,
  StandardPricingStrategy,
  PremiumPricingStrategy,
} from './pricing-strategy.js';
import { TaxDecorator, DiscountDecorator } from './tax-discount-decorators.js';
import { SubmitOrderCommand, CancelOrderCommand, OrderCommand } from './order-commands.js';
import {
  OrderEventPublisher,
  InventoryReservationObserver,
  EmailNotifierObserver,
} from './order-events.js';

export interface FulfillmentOptions {
  isPremium?: boolean;
  discountRate?: number;
  taxRate?: number;
}

export class OrderFulfillmentFacade {
  private readonly publisher: OrderEventPublisher = new OrderEventPublisher();
  private readonly inventoryObserver: InventoryReservationObserver = new InventoryReservationObserver();
  private readonly emailObserver: EmailNotifierObserver = new EmailNotifierObserver();
  private readonly orders: Map<string, Order> = new Map();
  private readonly commands: Map<string, OrderCommand> = new Map();

  constructor() {
    this.publisher.subscribe(this.inventoryObserver);
    this.publisher.subscribe(this.emailObserver);
  }

  /**
   * Method 1: Places an order using Builder aggregate, Strategy pricing,
   * Decorators, State transitions, Commands, and Observers.
   */
  public placeOrder(order: Order, options?: FulfillmentOptions): Order {
    let pricing: PricingStrategy = options?.isPremium
      ? new PremiumPricingStrategy()
      : new StandardPricingStrategy();

    if (options?.discountRate && options.discountRate > 0) {
      pricing = new DiscountDecorator(pricing, options.discountRate);
    }
    if (options?.taxRate && options.taxRate > 0) {
      pricing = new TaxDecorator(pricing, options.taxRate);
    }

    const command = new SubmitOrderCommand(order, pricing, this.publisher);
    command.execute();

    this.orders.set(order.id, order);
    this.commands.set(order.id, command);

    return order;
  }

  /**
   * Method 2: Cancels an order, rolling back or cancelling via Command and notifying observers.
   */
  public cancelOrder(orderOrId: string | Order): boolean {
    const order = typeof orderOrId === 'string' ? this.orders.get(orderOrId) : orderOrId;
    if (!order) {
      throw new Error(`Order not found: ${typeof orderOrId === 'string' ? orderOrId : orderOrId.id}`);
    }

    const command = new CancelOrderCommand(order, this.publisher);
    const success = command.execute();
    this.commands.set(order.id, command);
    return success;
  }

  public getOrder(orderId: string): Order | undefined {
    return this.orders.get(orderId);
  }

  public getLastCommand(orderId: string): OrderCommand | undefined {
    return this.commands.get(orderId);
  }

  public getPublisher(): OrderEventPublisher {
    return this.publisher;
  }

  public getInventoryObserver(): InventoryReservationObserver {
    return this.inventoryObserver;
  }

  public getEmailObserver(): EmailNotifierObserver {
    return this.emailObserver;
  }
}
