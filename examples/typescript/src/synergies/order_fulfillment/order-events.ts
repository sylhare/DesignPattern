import { Order } from './order-builder.js';

export type OrderEventType = 'ORDER_PLACED' | 'ORDER_CANCELLED' | 'ORDER_SHIPPED';

export interface OrderEvent {
  readonly type: OrderEventType;
  readonly order: Order;
  readonly timestamp: Date;
}

export interface OrderObserver {
  onEvent(event: OrderEvent): void;
}

export class OrderEventPublisher {
  private observers: OrderObserver[] = [];

  public subscribe(observer: OrderObserver): void {
    if (!this.observers.includes(observer)) {
      this.observers.push(observer);
    }
  }

  public unsubscribe(observer: OrderObserver): void {
    this.observers = this.observers.filter((obs) => obs !== observer);
  }

  public notify(event: OrderEvent): void {
    for (const observer of this.observers) {
      observer.onEvent(event);
    }
  }
}

export class InventoryReservationObserver implements OrderObserver {
  private reservations: Map<string, number> = new Map();
  private reservedOrders: Set<string> = new Set();

  onEvent(event: OrderEvent): void {
    if (event.type === 'ORDER_PLACED') {
      if (!this.reservedOrders.has(event.order.id)) {
        for (const item of event.order.items) {
          const current = this.reservations.get(item.id) ?? 0;
          this.reservations.set(item.id, current + item.quantity);
        }
        this.reservedOrders.add(event.order.id);
      }
    } else if (event.type === 'ORDER_CANCELLED') {
      if (this.reservedOrders.has(event.order.id)) {
        for (const item of event.order.items) {
          const current = this.reservations.get(item.id) ?? 0;
          this.reservations.set(item.id, Math.max(0, current - item.quantity));
        }
        this.reservedOrders.delete(event.order.id);
      }
    }
  }

  public isOrderReserved(orderId: string): boolean {
    return this.reservedOrders.has(orderId);
  }

  public getReservedQuantity(itemId: string): number {
    return this.reservations.get(itemId) ?? 0;
  }
}

export interface SentEmail {
  to: string;
  subject: string;
  body: string;
}

export class EmailNotifierObserver implements OrderObserver {
  public readonly sentEmails: SentEmail[] = [];

  onEvent(event: OrderEvent): void {
    if (event.type === 'ORDER_PLACED') {
      this.sentEmails.push({
        to: event.order.customerEmail,
        subject: `Order ${event.order.id} Confirmation`,
        body: `Your order for $${event.order.totalPrice.toFixed(2)} has been confirmed.`,
      });
    } else if (event.type === 'ORDER_CANCELLED') {
      this.sentEmails.push({
        to: event.order.customerEmail,
        subject: `Order ${event.order.id} Cancellation`,
        body: `Your order ${event.order.id} has been cancelled.`,
      });
    }
  }

  public getEmailsFor(email: string): SentEmail[] {
    return this.sentEmails.filter((e) => e.to === email);
  }
}
