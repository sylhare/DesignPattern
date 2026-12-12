---
id: law-of-demeter
title: Law of Demeter
sidebar_label: Law of Demeter
description: Principle of Least Knowledge, train-wreck chain call smells, and encapsulation refactoring techniques.
---

# Law of Demeter (Principle of Least Knowledge)

The **Law of Demeter (LoD)**, also known as the **Principle of Least Knowledge**, states that a given unit of software should only have knowledge of closely related units and should avoid reaching deeply into collaborator internals.

> *"Each unit should have only limited knowledge about other units: only units 'closely' related to the current unit. Talk only to your immediate friends; don't talk to strangers."*

```mermaid
flowchart TD
    subgraph Allowed ["Allowed Direct Friends"]
        M[Current Method / Object] --> This[this / self]
        M --> Param[Method Parameters]
        M --> Created[Objects instantiated locally]
        M --> Fields[Direct fields / instance variables]
    end
    subgraph Forbidden ["Forbidden Strangers"]
        M -.->|Train Wreck| Stranger["Stranger (a.getB().getC().doWork())"]
    end
```

---

## The "Train Wreck" Smell

A classic violation manifests as long method call chains reaching across object boundaries:

```typescript
// Anti-pattern: Train wreck chain call smell
function getCustomerPostalCode(order: Order): string {
  return order.getCustomer().getDeliveryAddress().getCity().getZipCode();
}
```

### Why This Is Dangerous
1. **Tight Coupling**: Any change to `Customer`, `Address`, or `City` breaks the calling function.
2. **Leaky Encapsulation**: Callers assume internal domain structure and object relationships.
3. **Testing Overhead**: Mocking requires deep hierarchies: `order.getCustomer()` returning a mock, whose `getDeliveryAddress()` returns another mock, etc.

---

## Remedy 1: Tell, Don't Ask

Instead of querying deep internal state to perform an operation, instruct the immediate collaborator to do the work.

### Before (Asking Deep Internals):
```java
// Anti-pattern: Caller navigates objects to deduct balance
Customer customer = order.getCustomer();
Wallet wallet = customer.getWallet();
if (wallet.getBalance() >= order.getTotal()) {
    wallet.deduct(order.getTotal());
}
```

### After (Telling Immediate Friend):
```java
// Remedy: Order tells Customer to pay; Customer tells Wallet
order.chargeCustomer();

// Inside Customer:
public void pay(Money amount) {
    this.wallet.deduct(amount);
}
```

---

## Remedy 2: Delegation & Wrapper Queries

Provide direct query methods on the immediate collaborator that delegate down the object graph.

```mermaid
sequenceDiagram
    participant Caller
    participant Order
    participant Customer
    participant Address

    Note over Caller,Address: Train Wreck Violation
    Caller->>Order: getCustomer()
    Caller->>Customer: getAddress()
    Caller->>Address: getZipCode()

    Note over Caller,Address: Law of Demeter Refactored
    Caller->>Order: getShippingZipCode()
    Order->>Customer: getShippingZipCode()
    Customer->>Address: getZipCode()
```

### Polyglot Refactoring Example

#### TypeScript
```typescript
export class Address {
  constructor(readonly street: string, readonly zipCode: string) {}
}

export class Customer {
  constructor(private readonly address: Address) {}

  get zipCode(): string {
    return this.address.zipCode;
  }
}

export class Order {
  constructor(private readonly customer: Customer) {}

  get destinationZipCode(): string {
    return this.customer.zipCode;
  }
}

// Caller only talks to immediate friend (Order):
const destination = order.destinationZipCode;
```

#### Go
```go
package demeter

type Address struct {
    ZipCode string
}

type Customer struct {
    address Address
}

func (c Customer) ZipCode() string {
    return c.address.ZipCode
}

type Order struct {
    customer Customer
}

func (o Order) DestinationZipCode() string {
    return o.customer.ZipCode()
}
```

---

## Fluent APIs vs. Law of Demeter

Does a builder pattern (`builder.withName("A").withAge(30).build()`) or stream pipeline (`list.stream().filter().map().collect()`) violate the Law of Demeter?

**No.** The Law of Demeter governs *structural coupling between different domain concepts*. 
- Returning `this` in a fluent builder does not expose foreign collaborator boundaries.
- Stream transformations return new data structures of the same abstraction pipeline rather than navigating deep object hierarchies.
