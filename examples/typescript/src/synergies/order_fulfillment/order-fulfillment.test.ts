import { describe, it, expect, beforeEach } from 'vitest';
import { OrderBuilder, Order } from './order-builder.js';
import { StandardPricingStrategy, PremiumPricingStrategy } from './pricing-strategy.js';
import { TaxDecorator, DiscountDecorator } from './tax-discount-decorators.js';
import { DraftState, PaidState, ShippedState, CancelledState } from './order-state.js';
import { SubmitOrderCommand, CancelOrderCommand } from './order-commands.js';
import {
  OrderEventPublisher,
  InventoryReservationObserver,
  EmailNotifierObserver,
} from './order-events.js';
import { OrderFulfillmentFacade } from './order-fulfillment-facade.js';

describe('Order Fulfillment Engine - 7-Pattern Synergy', () => {
  describe('Pattern 1: Builder Pattern (Order Construction & Validation)', () => {
    it('successfully builds an Order with valid attributes', () => {
      const order = new OrderBuilder()
        .withId('ord-101')
        .withCustomerEmail('customer@example.com')
        .addItem({ id: 'item-1', name: 'Mechanical Keyboard', price: 120.0, quantity: 1 })
        .addItem('item-2', 'Keycap Set', 30.0, 2)
        .build();

      expect(order.id).toBe('ord-101');
      expect(order.customerEmail).toBe('customer@example.com');
      expect(order.items).toHaveLength(2);
      expect(order.subtotal).toBe(180.0);
      expect(order.status).toBe('DRAFT');
    });

    it('rejects order with empty id', () => {
      expect(() =>
        new OrderBuilder()
          .withCustomerEmail('customer@example.com')
          .addItem('item-1', 'Mouse', 50, 1)
          .build()
      ).toThrow('Order ID cannot be empty');
    });

    it('rejects order with invalid email', () => {
      expect(() =>
        new OrderBuilder()
          .withId('ord-invalid')
          .withCustomerEmail('not-an-email')
          .addItem('item-1', 'Mouse', 50, 1)
          .build()
      ).toThrow('Invalid customer email');
    });

    it('rejects order without items', () => {
      expect(() =>
        new OrderBuilder()
          .withId('ord-empty')
          .withCustomerEmail('customer@example.com')
          .build()
      ).toThrow('Order must contain at least one item');
    });

    it('rejects item with negative price or zero quantity', () => {
      const builder = new OrderBuilder();
      expect(() => builder.addItem('i1', 'Bad Item', -10, 1)).toThrow('Item price cannot be negative');
      expect(() => builder.addItem('i1', 'Bad Item', 10, 0)).toThrow('Item quantity must be greater than zero');
    });
  });

  describe('Pattern 2: Strategy Pattern (Standard vs Premium Pricing)', () => {
    it('calculates price using StandardPricingStrategy', () => {
      const order = new OrderBuilder()
        .withId('ord-strat-1')
        .withCustomerEmail('user@example.com')
        .addItem('p1', 'Product 1', 100, 2)
        .build();

      const standard = new StandardPricingStrategy();
      expect(standard.calculate(order)).toBe(200.0);
    });

    it('calculates price using PremiumPricingStrategy with discount', () => {
      const order = new OrderBuilder()
        .withId('ord-strat-2')
        .withCustomerEmail('vip@example.com')
        .addItem('p1', 'Product 1', 100, 2)
        .build();

      const premium = new PremiumPricingStrategy(0.15); // 15% discount
      expect(premium.calculate(order)).toBe(170.0);
    });
  });

  describe('Pattern 3: Decorator Pattern (Tax and Discount Decorators)', () => {
    it('decorates pricing strategy with TaxDecorator', () => {
      const order = new OrderBuilder()
        .withId('ord-dec-1')
        .withCustomerEmail('user@example.com')
        .addItem('p1', 'Item', 100, 1)
        .build();

      const standard = new StandardPricingStrategy();
      const withTax = new TaxDecorator(standard, 0.20); // +20% VAT
      expect(withTax.calculate(order)).toBe(120.0);
    });

    it('composes Tax and Discount decorators on a Strategy', () => {
      const order = new OrderBuilder()
        .withId('ord-dec-2')
        .withCustomerEmail('user@example.com')
        .addItem('p1', 'Item', 200, 1)
        .build();

      const standard = new StandardPricingStrategy();
      // 10% coupon discount on 200 = 180, then 10% tax on 180 = 198
      const discounted = new DiscountDecorator(standard, 0.10);
      const withTax = new TaxDecorator(discounted, 0.10);

      expect(withTax.calculate(order)).toBe(198.0);
    });
  });

  describe('Pattern 4: State Pattern (Order Lifecycle Transitions)', () => {
    let order: Order;

    beforeEach(() => {
      order = new OrderBuilder()
        .withId('ord-state-1')
        .withCustomerEmail('state@example.com')
        .addItem('p1', 'Widget', 50, 1)
        .build();
    });

    it('follows Draft -> Paid -> Shipped lifecycle', () => {
      expect(order.status).toBe('DRAFT');
      expect(order.getState()).toBeInstanceOf(DraftState);
      order.pay();
      expect(order.status).toBe('PAID');
      expect(order.getState()).toBeInstanceOf(PaidState);
      order.ship();
      expect(order.status).toBe('SHIPPED');
      expect(order.getState()).toBeInstanceOf(ShippedState);
    });

    it('allows cancelling from Draft and Paid states', () => {
      order.cancel();
      expect(order.status).toBe('CANCELLED');
      expect(order.getState()).toBeInstanceOf(CancelledState);

      const paidOrder = new OrderBuilder()
        .withId('ord-state-2')
        .withCustomerEmail('state2@example.com')
        .addItem('p1', 'Widget', 50, 1)
        .build();
      paidOrder.pay();
      paidOrder.cancel();
      expect(paidOrder.status).toBe('CANCELLED');
      expect(paidOrder.getState()).toBeInstanceOf(CancelledState);
    });

    it('rejects invalid transitions', () => {
      expect(() => order.ship()).toThrow('Cannot ship an order in DRAFT state');

      order.pay();
      expect(() => order.pay()).toThrow('Order is already paid');

      order.ship();
      expect(() => order.cancel()).toThrow('Cannot cancel an order that has already been shipped');
      expect(() => order.pay()).toThrow('Cannot pay an order that has already been shipped');
      expect(() => order.ship()).toThrow('Order is already shipped');
    });
  });

  describe('Pattern 5: Command Pattern (Execute & Undo)', () => {
    it('executes SubmitOrderCommand and undoes it successfully', () => {
      const order = new OrderBuilder()
        .withId('ord-cmd-1')
        .withCustomerEmail('cmd@example.com')
        .addItem('p1', 'Gadget', 100, 1)
        .build();

      const publisher = new OrderEventPublisher();
      const inventory = new InventoryReservationObserver();
      publisher.subscribe(inventory);

      const command = new SubmitOrderCommand(order, new StandardPricingStrategy(), publisher);

      expect(order.status).toBe('DRAFT');
      expect(inventory.isOrderReserved(order.id)).toBe(false);

      command.execute();
      expect(order.status).toBe('PAID');
      expect(order.totalPrice).toBe(100.0);
      expect(inventory.isOrderReserved(order.id)).toBe(true);

      command.undo();
      expect(order.status).toBe('DRAFT');
      expect(inventory.isOrderReserved(order.id)).toBe(false);
    });

    it('executes CancelOrderCommand and undoes it', () => {
      const order = new OrderBuilder()
        .withId('ord-cmd-2')
        .withCustomerEmail('cmd2@example.com')
        .addItem('p1', 'Gadget', 100, 1)
        .build();

      const publisher = new OrderEventPublisher();
      const inventory = new InventoryReservationObserver();
      publisher.subscribe(inventory);

      const submitCmd = new SubmitOrderCommand(order, new StandardPricingStrategy(), publisher);
      submitCmd.execute();
      expect(order.status).toBe('PAID');
      expect(inventory.isOrderReserved(order.id)).toBe(true);

      const cancelCmd = new CancelOrderCommand(order, publisher);
      cancelCmd.execute();
      expect(order.status).toBe('CANCELLED');
      expect(inventory.isOrderReserved(order.id)).toBe(false);

      cancelCmd.undo();
      expect(order.status).toBe('PAID');
      expect(inventory.isOrderReserved(order.id)).toBe(true);
    });
  });

  describe('Pattern 6: Observer Pattern (Inventory & Email Observers)', () => {
    it('notifies subscribers upon order events', () => {
      const publisher = new OrderEventPublisher();
      const inventory = new InventoryReservationObserver();
      const emailNotifier = new EmailNotifierObserver();

      publisher.subscribe(inventory);
      publisher.subscribe(emailNotifier);

      const order = new OrderBuilder()
        .withId('ord-obs-1')
        .withCustomerEmail('observer@example.com')
        .addItem('item-A', 'Laptop', 1000, 2)
        .build();

      order.totalPrice = 2000;

      publisher.notify({ type: 'ORDER_PLACED', order, timestamp: new Date() });

      expect(inventory.isOrderReserved('ord-obs-1')).toBe(true);
      expect(inventory.getReservedQuantity('item-A')).toBe(2);
      expect(emailNotifier.sentEmails).toHaveLength(1);
      expect(emailNotifier.sentEmails[0].to).toBe('observer@example.com');
      expect(emailNotifier.sentEmails[0].subject).toContain('ord-obs-1 Confirmation');

      publisher.notify({ type: 'ORDER_CANCELLED', order, timestamp: new Date() });
      expect(inventory.isOrderReserved('ord-obs-1')).toBe(false);
      expect(inventory.getReservedQuantity('item-A')).toBe(0);
      expect(emailNotifier.sentEmails).toHaveLength(2);
      expect(emailNotifier.sentEmails[1].subject).toContain('ord-obs-1 Cancellation');
    });
  });

  describe('Pattern 7: Facade Pattern (End-to-End Synergy Orchestration)', () => {
    let facade: OrderFulfillmentFacade;

    beforeEach(() => {
      facade = new OrderFulfillmentFacade();
    });

    it('places an order through the facade with strategy and decorators', () => {
      const order = new OrderBuilder()
        .withId('ord-facade-1')
        .withCustomerEmail('buyer@example.com')
        .addItem('sku-1', 'Monitor', 300, 1)
        .addItem('sku-2', 'Cable', 20, 2)
        .build(); // Subtotal: 340

      // Premium (10% off -> 306), Discount (10% off -> 275.4), Tax (10% tax -> 302.94)
      const fulfilled = facade.placeOrder(order, {
        isPremium: true,
        discountRate: 0.10,
        taxRate: 0.10,
      });

      expect(fulfilled.status).toBe('PAID');
      expect(fulfilled.totalPrice).toBe(302.94);

      // Verify inventory observer updated
      const inventory = facade.getInventoryObserver();
      expect(inventory.isOrderReserved('ord-facade-1')).toBe(true);
      expect(inventory.getReservedQuantity('sku-1')).toBe(1);
      expect(inventory.getReservedQuantity('sku-2')).toBe(2);

      // Verify email notifier updated
      const emails = facade.getEmailObserver().getEmailsFor('buyer@example.com');
      expect(emails).toHaveLength(1);
      expect(emails[0].subject).toContain('ord-facade-1 Confirmation');
    });

    it('cancels an order through the facade (2nd method)', () => {
      const order = new OrderBuilder()
        .withId('ord-facade-2')
        .withCustomerEmail('buyer2@example.com')
        .addItem('sku-9', 'Desk', 500, 1)
        .build();

      facade.placeOrder(order);
      expect(order.status).toBe('PAID');
      expect(facade.getInventoryObserver().isOrderReserved('ord-facade-2')).toBe(true);

      const cancelled = facade.cancelOrder('ord-facade-2');
      expect(cancelled).toBe(true);
      expect(order.status).toBe('CANCELLED');
      expect(facade.getInventoryObserver().isOrderReserved('ord-facade-2')).toBe(false);

      const emails = facade.getEmailObserver().getEmailsFor('buyer2@example.com');
      expect(emails).toHaveLength(2);
      expect(emails[1].subject).toContain('ord-facade-2 Cancellation');
    });
  });
});
