export interface IdlePayment {
  readonly status: 'idle';
}

export interface PendingPayment {
  readonly status: 'pending';
  readonly transactionId: string;
  readonly amount: number;
  readonly startedAt: number;
}

export interface SuccessPayment {
  readonly status: 'success';
  readonly transactionId: string;
  readonly amount: number;
  readonly receiptUrl: string;
  readonly completedAt: number;
}

export interface FailedPayment {
  readonly status: 'failed';
  readonly transactionId?: string;
  readonly amount: number;
  readonly error: string;
  readonly code: number;
  readonly retryable: boolean;
}

export type PaymentState =
  | IdlePayment
  | PendingPayment
  | SuccessPayment
  | FailedPayment;

export type PaymentEvent =
  | { type: 'START'; transactionId: string; amount: number; timestamp?: number }
  | { type: 'SUCCEED'; receiptUrl: string; timestamp?: number }
  | { type: 'FAIL'; error: string; code: number; retryable: boolean }
  | { type: 'RESET' };

/**
 * Exhaustiveness check utility for TypeScript switch / discriminated union narrowing.
 * At compile-time, ensures all cases of union type are handled.
 * At runtime, throws an error if an unhandled case is reached.
 */
export function assertNever(value: never, message: string = 'Unhandled discriminated union variant'): never {
  throw new Error(`${message}: ${JSON.stringify(value)}`);
}

export interface PaymentMatcher<R> {
  idle: (state: IdlePayment) => R;
  pending: (state: PendingPayment) => R;
  success: (state: SuccessPayment) => R;
  failed: (state: FailedPayment) => R;
}

/**
 * Functional pattern matching utility on PaymentState.
 */
export function matchPayment<R>(state: PaymentState, matcher: PaymentMatcher<R>): R {
  switch (state.status) {
    case 'idle':
      return matcher.idle(state);
    case 'pending':
      return matcher.pending(state);
    case 'success':
      return matcher.success(state);
    case 'failed':
      return matcher.failed(state);
    default:
      return assertNever(state);
  }
}

/**
 * Pure transition reducer enforcing valid state machine progressions.
 */
export function transitionPayment(state: PaymentState, event: PaymentEvent): PaymentState {
  switch (event.type) {
    case 'START':
      if (state.status !== 'idle' && state.status !== 'failed') {
        throw new Error(`Cannot start payment from status ${state.status}`);
      }
      return {
        status: 'pending',
        transactionId: event.transactionId,
        amount: event.amount,
        startedAt: event.timestamp ?? Date.now(),
      };

    case 'SUCCEED':
      if (state.status !== 'pending') {
        throw new Error(`Cannot succeed payment from status ${state.status}`);
      }
      return {
        status: 'success',
        transactionId: state.transactionId,
        amount: state.amount,
        receiptUrl: event.receiptUrl,
        completedAt: event.timestamp ?? Date.now(),
      };

    case 'FAIL':
      if (state.status !== 'pending') {
        throw new Error(`Cannot fail payment from status ${state.status}`);
      }
      return {
        status: 'failed',
        transactionId: state.transactionId,
        amount: state.amount,
        error: event.error,
        code: event.code,
        retryable: event.retryable,
      };

    case 'RESET':
      return { status: 'idle' };

    default:
      return assertNever(event);
  }
}
