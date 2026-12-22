---
id: law-of-demeter
title: Law of Demeter
sidebar_label: Law of Demeter
description: Principle of Least Knowledge, train-wreck chain call smells, and encapsulation refactoring techniques.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Law of Demeter (Principle of Least Knowledge)

The **Law of Demeter (LoD)**, also known as the **Principle of Least Knowledge**,
states that a given unit of software should only have knowledge of closely related units and should avoid reaching
deeply into collaborator internals.

> *"Each unit should have only limited knowledge about other units: only units 'closely' related to the current unit. Talk only to your immediate friends; don't talk to strangers."*

```escalidraw
{
  "elements": [
    {
      "id": "lod_source",
      "type": "rectangle",
      "x": 310,
      "y": 140,
      "width": 220,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_source_text",
      "type": "text",
      "x": 310,
      "y": 155,
      "width": 220,
      "height": 35,
      "text": "Current Method / Object",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_this",
      "type": "rectangle",
      "x": 20,
      "y": 30,
      "width": 180,
      "height": 55,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_this_text",
      "type": "text",
      "x": 20,
      "y": 42,
      "width": 180,
      "height": 30,
      "text": "this / self",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_arr_this",
      "type": "arrow",
      "x": 310,
      "y": 150,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [-110, -75]],
      "strokeColor": "#2b8a3e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "lod_label_this",
      "type": "text",
      "x": 215,
      "y": 90,
      "width": 60,
      "height": 20,
      "text": "Allowed",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#2b8a3e"
    },
    {
      "id": "lod_param",
      "type": "rectangle",
      "x": 20,
      "y": 230,
      "width": 180,
      "height": 55,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_param_text",
      "type": "text",
      "x": 20,
      "y": 242,
      "width": 180,
      "height": 30,
      "text": "Method Parameters",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_arr_param",
      "type": "arrow",
      "x": 310,
      "y": 195,
      "width": 110,
      "height": 50,
      "points": [[0, 0], [-110, 50]],
      "strokeColor": "#2b8a3e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "lod_label_param",
      "type": "text",
      "x": 215,
      "y": 200,
      "width": 60,
      "height": 20,
      "text": "Allowed",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#2b8a3e"
    },
    {
      "id": "lod_created",
      "type": "rectangle",
      "x": 640,
      "y": 30,
      "width": 200,
      "height": 55,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_created_text",
      "type": "text",
      "x": 640,
      "y": 42,
      "width": 200,
      "height": 30,
      "text": "Objects Created Locally",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_arr_created",
      "type": "arrow",
      "x": 530,
      "y": 150,
      "width": 110,
      "height": 75,
      "points": [[0, 0], [110, -75]],
      "strokeColor": "#2b8a3e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "lod_label_created",
      "type": "text",
      "x": 565,
      "y": 90,
      "width": 60,
      "height": 20,
      "text": "Allowed",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#2b8a3e"
    },
    {
      "id": "lod_fields",
      "type": "rectangle",
      "x": 640,
      "y": 230,
      "width": 200,
      "height": 55,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_fields_text",
      "type": "text",
      "x": 640,
      "y": 242,
      "width": 200,
      "height": 30,
      "text": "Direct Fields / Collaborators",
      "fontSize": 14,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_arr_fields",
      "type": "arrow",
      "x": 530,
      "y": 195,
      "width": 110,
      "height": 50,
      "points": [[0, 0], [110, 50]],
      "strokeColor": "#2b8a3e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "lod_label_fields",
      "type": "text",
      "x": 565,
      "y": 200,
      "width": 60,
      "height": 20,
      "text": "Allowed",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#2b8a3e"
    },
    {
      "id": "lod_stranger",
      "type": "rectangle",
      "x": 240,
      "y": 350,
      "width": 360,
      "height": 55,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#ffe3e3",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "lod_stranger_text",
      "type": "text",
      "x": 240,
      "y": 362,
      "width": 360,
      "height": 30,
      "text": "Stranger: a.getB().getC().doWork()",
      "fontSize": 15,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "lod_arr_stranger",
      "type": "arrow",
      "x": 420,
      "y": 205,
      "width": 0,
      "height": 145,
      "points": [[0, 0], [0, 145]],
      "strokeColor": "#e03131",
      "strokeWidth": 2,
      "strokeStyle": "dashed",
      "endArrowhead": "arrow"
    },
    {
      "id": "lod_label_stranger",
      "type": "text",
      "x": 435,
      "y": 268,
      "width": 190,
      "height": 20,
      "text": "FORBIDDEN (Train Wreck)",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "left",
      "verticalAlign": "middle",
      "strokeColor": "#e03131"
    }
  ]
}
```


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


## Remedy 1: Tell, Don't Ask

Instead of querying deep internal state to perform an operation, instruct the immediate collaborator to do the work.

### Before (Asking Deep Internals)

```java
// Anti-pattern: Caller navigates objects to deduct balance
Customer customer = order.getCustomer();
Wallet wallet = customer.getWallet();
if (wallet.getBalance() >= order.getTotal()) {
    wallet.deduct(order.getTotal());
}
```

### After (Telling Immediate Friend)

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
// Caller instructs its immediate collaborator (Order)
order.chargeCustomer();

// Inside Customer:
class Customer {
  constructor(private readonly wallet: Wallet) {}

  pay(amount: Money): void {
    this.wallet.deduct(amount);
  }
}
```

</TabItem>
<TabItem value="java" label="Java">

```java
// Remedy: Order tells Customer to pay; Customer tells Wallet
order.chargeCustomer();

// Inside Customer:
public void pay(Money amount) {
    this.wallet.deduct(amount);
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
# Caller tells Order; Order tells Customer; Customer tells Wallet
order.charge_customer()


class Customer:
    def __init__(self, wallet: Wallet) -> None:
        self._wallet = wallet

    def pay(self, amount: Money) -> None:
        self._wallet.deduct(amount)
```

</TabItem>
</Tabs>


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

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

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

</TabItem>
<TabItem value="go" label="Go">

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

</TabItem>
<TabItem value="python" label="Python">

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Address:
    street: str
    zip_code: str


class Customer:
    def __init__(self, address: Address) -> None:
        self._address = address

    @property
    def zip_code(self) -> str:
        return self._address.zip_code


class Order:
    def __init__(self, customer: Customer) -> None:
        self._customer = customer

    @property
    def destination_zip_code(self) -> str:
        return self._customer.zip_code
```

</TabItem>
</Tabs>


## Fluent APIs vs. Law of Demeter

Does a builder pattern (`builder.withName("A").withAge(30).build()`) or stream pipeline
(`list.stream().filter().map().collect()`) violate the Law of Demeter?

**No.** The Law of Demeter governs *structural coupling between different domain concepts*.
- Returning `this` in a fluent builder does not expose foreign collaborator boundaries. See the runnable [Builder](../patterns/creational/builder.md) and [Facade](../patterns/structural/facade.md) examples in the repository:
  - TypeScript: [`facade.ts`][1], [`builder.ts`][2]
  - Go: [`facade.go`][3], [`builder.go`][4]
  - Python: [`aggregate.py`][5] (Aggregate Root encapsulating `OrderLine` access)
- Stream transformations return new data structures of the same abstraction pipeline rather than navigating deep object hierarchies.


## Further Reading & References

- Karl J. Lieberherr & Ian M. Holland, *Assuring Good Style for Object-Oriented Programs* (IEEE Software, 1989)
- [Martin Fowler: TellDontAsk][6]
- [Refactoring.Guru: Message Chains Code Smell][7]
- [Refactoring.Guru: Hide Delegate][8]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/structural/facade.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/patterns/creational/builder.ts
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/structural/facade.go
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/patterns/creational/builder.go
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/ddd_slice/aggregate.py
[6]: https://martinfowler.com/bliki/TellDontAsk.html
[7]: https://refactoring.guru/smells/message-chains
[8]: https://refactoring.guru/hide-delegate
