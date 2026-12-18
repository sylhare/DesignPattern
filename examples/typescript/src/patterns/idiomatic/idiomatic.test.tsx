import { describe, it, expect } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import {
  Tabs,
  TabsTrigger,
  useCounter,
  clampValue,
  matchPayment,
  transitionPayment,
  assertNever,
  createUserId,
  createOrderId,
  createEmail,
  createPositiveNumber,
  createOrderRecord,
  isUserId,
  isOrderId,
  type PaymentState,
} from './index.js';

describe('TypeScript & React Idiomatic Patterns', () => {
  describe('React Compound Components (Tabs)', () => {
    it('renders uncontrolled Tabs with default tab active', () => {
      const html = renderToStaticMarkup(
        <Tabs defaultValue="account">
          <Tabs.List>
            <Tabs.Trigger value="account">Account</Tabs.Trigger>
            <Tabs.Trigger value="password">Password</Tabs.Trigger>
          </Tabs.List>
          <Tabs.Panel value="account">Account Content</Tabs.Panel>
          <Tabs.Panel value="password">Password Content</Tabs.Panel>
        </Tabs>
      );

      expect(html).toContain('Account Content');
      expect(html).not.toContain('Password Content');
      expect(html).toContain('aria-selected="true"');
      expect(html).toContain('data-state="active"');
    });

    it('renders controlled Tabs when value is provided', () => {
      const html = renderToStaticMarkup(
        <Tabs value="password" defaultValue="account">
          <Tabs.List>
            <Tabs.Trigger value="account">Account</Tabs.Trigger>
            <Tabs.Trigger value="password">Password</Tabs.Trigger>
          </Tabs.List>
          <Tabs.Panel value="account">Account Content</Tabs.Panel>
          <Tabs.Panel value="password">Password Content</Tabs.Panel>
        </Tabs>
      );

      expect(html).toContain('Password Content');
      expect(html).not.toContain('Account Content');
    });

    it('throws when compound subcomponent is rendered outside Tabs root', () => {
      expect(() => {
        renderToStaticMarkup(<TabsTrigger value="orphan">Orphan Trigger</TabsTrigger>);
      }).toThrow('Tabs compound subcomponents must be used within a <Tabs> provider');
    });
  });

  describe('React Custom Hooks (useCounter)', () => {
    it('clamps values with clampValue utility', () => {
      expect(clampValue(5, 0, 10)).toBe(5);
      expect(clampValue(-2, 0, 10)).toBe(0);
      expect(clampValue(15, 0, 10)).toBe(10);
      expect(clampValue(42)).toBe(42);
    });

    it('initializes hook state within provided bounds inside component', () => {
      function CounterView({ initial, min, max }: { initial: number; min: number; max: number }) {
        const { count } = useCounter(initial, { min, max });
        return <span data-testid="count">{count}</span>;
      }

      const clampedHtml = renderToStaticMarkup(<CounterView initial={100} min={0} max={50} />);
      expect(clampedHtml).toContain('50');

      const regularHtml = renderToStaticMarkup(<CounterView initial={25} min={0} max={50} />);
      expect(regularHtml).toContain('25');
    });
  });

  describe('Discriminated Unions & Exhaustiveness Checking', () => {
    it('matches payment states exhaustively', () => {
      const idle: PaymentState = { status: 'idle' };
      const pending: PaymentState = {
        status: 'pending',
        transactionId: 'txn_123',
        amount: 49.99,
        startedAt: 1000,
      };
      const success: PaymentState = {
        status: 'success',
        transactionId: 'txn_123',
        amount: 49.99,
        receiptUrl: 'https://pay.example.com/receipt/123',
        completedAt: 1200,
      };
      const failed: PaymentState = {
        status: 'failed',
        transactionId: 'txn_123',
        amount: 49.99,
        error: 'Insufficient funds',
        code: 402,
        retryable: true,
      };

      const matcher = {
        idle: () => 'Ready to pay',
        pending: (s: typeof pending) => `Processing ${s.transactionId}`,
        success: (s: typeof success) => `Paid: ${s.receiptUrl}`,
        failed: (s: typeof failed) => `Failed: ${s.error}`,
      };

      expect(matchPayment(idle, matcher)).toBe('Ready to pay');
      expect(matchPayment(pending, matcher)).toBe('Processing txn_123');
      expect(matchPayment(success, matcher)).toBe('Paid: https://pay.example.com/receipt/123');
      expect(matchPayment(failed, matcher)).toBe('Failed: Insufficient funds');
    });

    it('manages transitions according to domain state machine', () => {
      let state: PaymentState = { status: 'idle' };

      state = transitionPayment(state, {
        type: 'START',
        transactionId: 'txn_999',
        amount: 15.0,
        timestamp: 100,
      });
      expect(state.status).toBe('pending');

      state = transitionPayment(state, {
        type: 'SUCCEED',
        receiptUrl: 'https://pay.example.com/rcpt',
        timestamp: 200,
      });
      expect(state.status).toBe('success');

      state = transitionPayment(state, { type: 'RESET' });
      expect(state.status).toBe('idle');
    });

    it('rejects invalid state transitions', () => {
      const idle: PaymentState = { status: 'idle' };
      expect(() => {
        transitionPayment(idle, { type: 'SUCCEED', receiptUrl: 'https://fake.url' });
      }).toThrow('Cannot succeed payment from status idle');
    });

    it('assertNever throws on unknown values at runtime', () => {
      expect(() => {
        assertNever('unexpected' as never);
      }).toThrow('Unhandled discriminated union variant: "unexpected"');
    });
  });

  describe('Nominal Branded Types', () => {
    it('creates validated branded identifiers and quantities', () => {
      const userId = createUserId('usr_abc123');
      const orderId = createOrderId('ord_xyz789');
      const email = createEmail('dev@designpatterns.org');
      const amount = createPositiveNumber(99.5);

      const record = createOrderRecord(userId, orderId, email, amount);
      expect(record.userId).toBe('usr_abc123');
      expect(record.orderId).toBe('ord_xyz789');
      expect(record.contactEmail).toBe('dev@designpatterns.org');
      expect(record.amount).toBe(99.5);
    });

    it('rejects invalid branded inputs with type guards and creators', () => {
      expect(isUserId('invalid-user')).toBe(false);
      expect(isOrderId('invalid-order')).toBe(false);

      expect(() => createUserId('bad_id')).toThrow('Invalid UserId format');
      expect(() => createOrderId('bad_id')).toThrow('Invalid OrderId format');
      expect(() => createEmail('not-an-email')).toThrow('Invalid Email address');
      expect(() => createPositiveNumber(-5)).toThrow('Invalid positive number');
      expect(() => createPositiveNumber(0)).toThrow('Invalid positive number');
    });
  });
});
