declare const __brand: unique symbol;

/**
 * Nominal Brand type constructor for TypeScript.
 * Enforces compile-time type safety preventing accidental substitution of structurally identical primitives.
 */
export type Brand<T, B extends string> = T & { readonly [__brand]: B };

export type UserId = Brand<string, 'UserId'>;
export type OrderId = Brand<string, 'OrderId'>;
export type Email = Brand<string, 'Email'>;
export type PositiveNumber = Brand<number, 'PositiveNumber'>;

export function isUserId(value: string): value is UserId {
  return typeof value === 'string' && value.trim().length > 0 && /^usr_[a-zA-Z0-9_-]+$/.test(value);
}

export function createUserId(raw: string): UserId {
  if (!isUserId(raw)) {
    throw new Error(`Invalid UserId format: "${raw}". Must match /^usr_[a-zA-Z0-9_-]+$/`);
  }
  return raw;
}

export function isOrderId(value: string): value is OrderId {
  return typeof value === 'string' && value.trim().length > 0 && /^ord_[a-zA-Z0-9_-]+$/.test(value);
}

export function createOrderId(raw: string): OrderId {
  if (!isOrderId(raw)) {
    throw new Error(`Invalid OrderId format: "${raw}". Must match /^ord_[a-zA-Z0-9_-]+$/`);
  }
  return raw;
}

export function isEmail(value: string): value is Email {
  return typeof value === 'string' && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

export function createEmail(raw: string): Email {
  if (!isEmail(raw)) {
    throw new Error(`Invalid Email address: "${raw}"`);
  }
  return raw;
}

export function isPositiveNumber(value: number): value is PositiveNumber {
  return typeof value === 'number' && !Number.isNaN(value) && value > 0;
}

export function createPositiveNumber(raw: number): PositiveNumber {
  if (!isPositiveNumber(raw)) {
    throw new Error(`Invalid positive number: ${raw}. Must be strictly greater than 0.`);
  }
  return raw;
}

export interface UserOrderRecord {
  userId: UserId;
  orderId: OrderId;
  contactEmail: Email;
  amount: PositiveNumber;
}

export function createOrderRecord(
  userId: UserId,
  orderId: OrderId,
  contactEmail: Email,
  amount: PositiveNumber
): UserOrderRecord {
  return {
    userId,
    orderId,
    contactEmail,
    amount,
  };
}
