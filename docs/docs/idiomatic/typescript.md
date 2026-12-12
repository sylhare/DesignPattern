---
id: typescript
title: TypeScript Idiomatic Patterns
sidebar_label: TypeScript
description: "Modern type system patterns in TypeScript: Discriminated Unions, Exhaustiveness Checking, and Nominal Branding."
---

# TypeScript Idiomatic Patterns

TypeScript's structural type system provides unique design patterns that differ fundamentally from nominal, class-based object-oriented architectures. By combining algebraic data types, type narrowing, and phantom type branding, TypeScript achieves compile-time safety and expressive domain modeling without heavy runtime overhead.

---

## 1. Discriminated Unions & Exhaustiveness Checking

### Intent & Problem
In complex business domains, entities transition across distinct states (e.g., payment workflows, order processing, network responses). In classic OOP, teams often represent these states with classes sharing an interface or abstract base (GoF State or Visitor patterns), or by placing nullable fields on a single sprawling class.

A **Discriminated Union** (tagged union) models mutually exclusive variants using a shared literal discriminator property (such as `status` or `type`). When combined with an **exhaustiveness check** (`assertNever`), the compiler guarantees that every variant is handled.

### Implementation

```typescript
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

/**
 * Compile-time exhaustiveness check. If any variant of PaymentState
 * is omitted in a switch, TypeScript fails to compile here.
 */
export function assertNever(value: never, message: string = 'Unhandled variant'): never {
  throw new Error(`${message}: ${JSON.stringify(value)}`);
}

export function formatPaymentStatus(state: PaymentState): string {
  switch (state.status) {
    case 'idle':
      return 'Ready for checkout';
    case 'pending':
      return `Processing transaction ${state.transactionId} for $${state.amount}`;
    case 'success':
      return `Paid $${state.amount}. Receipt: ${state.receiptUrl}`;
    case 'failed':
      return `Failed (${state.code}): ${state.error} (Retryable: ${state.retryable})`;
    default:
      return assertNever(state);
  }
}
```

### Comparison to GoF Patterns
- **GoF State Pattern**: In GoF, each state is a class holding references to context and mutating state machines via polymorphic methods. In TypeScript, discriminated unions represent pure data snapshots, decoupled from behavior. State transitions become pure reducer functions `(state, event) => newState`.
- **GoF Visitor Pattern**: Adding new operations across all state variants in GoF requires modifying the Visitor interface and re-implementing visit methods. With discriminated unions, any function can pattern-match across the variants without modifying existing classes or interfaces.

### When to Use & When NOT to Use

#### When to Use
- Managing domain entities with mutually exclusive states (e.g. payment lifecycle, network response variants, parser AST tokens).
- Reducer-based state architectures (Redux, React `useReducer`) where actions and states map to discrete tagged variants with strict exhaustiveness checking.

#### When NOT to Use
- Open, dynamic plugin hierarchies where external consumers must introduce new states at runtime without modifying the central union definition (prefer polymorphic interfaces or Strategy).

---

## 2. Nominal Branding (Branded Types)

### Intent & Problem
TypeScript's type system is **structural**: if two types share the same shape, they are interchangeable. For example, `type UserId = string` and `type OrderId = string` are completely assignable to one another:

```typescript
function cancelOrder(orderId: OrderId, userId: UserId) { ... }
cancelOrder(userId, orderId); // Compiles without error! High-risk bug.
```

**Nominal Branding** attaches a compile-time "brand" (a unique phantom property or symbol) to a primitive, preventing accidental cross-assignment while incurring zero runtime memory overhead.

### Implementation

```typescript
declare const __brand: unique symbol;

export type Brand<T, B extends string> = T & { readonly [__brand]: B };

export type UserId = Brand<string, 'UserId'>;
export type OrderId = Brand<string, 'OrderId'>;
export type Email = Brand<string, 'Email'>;
export type PositiveNumber = Brand<number, 'PositiveNumber'>;

// Smart constructor & runtime validator
export function isUserId(value: string): value is UserId {
  return typeof value === 'string' && /^usr_[a-zA-Z0-9_-]+$/.test(value);
}

export function createUserId(raw: string): UserId {
  if (!isUserId(raw)) {
    throw new Error(`Invalid UserId format: "${raw}"`);
  }
  return raw;
}

export function isOrderId(value: string): value is OrderId {
  return typeof value === 'string' && /^ord_[a-zA-Z0-9_-]+$/.test(value);
}

export function createOrderId(raw: string): OrderId {
  if (!isOrderId(raw)) {
    throw new Error(`Invalid OrderId format: "${raw}"`);
  }
  return raw;
}
```

### Why TypeScript Provides This Idiom
Because JavaScript has no nominal types and TypeScript erases all type annotations at compile time, branded types provide strict compile-time distinction for domain identifiers and validated primitives without creating heap-allocated wrapper objects (`new UserId(...)`).

### Comparison to GoF Patterns
- **Primitive Obsession / Value Object**: In classic OOP, preventing primitive obsession requires creating full classes (e.g. `class UserId { constructor(private val: string) {} }`), adding GC pressure and serialization ceremony. Branded types yield true zero-cost Value Objects that remain plain JSON strings or numbers at runtime.

### When to Use & When NOT to Use

#### When to Use
- Preventing argument transposition bugs when multiple identifiers share the same primitive representation (`UserId`, `OrderId`, `AccountId`).
- Enforcing validated string/number formats at compile time (`Email`, `PositiveNumber`, `NonEmptyString`) with smart constructors.

#### When NOT to Use
- Internal utility scripts where primitive obsessions pose no domain integrity risks and the validation overhead outweighs safety benefits.
