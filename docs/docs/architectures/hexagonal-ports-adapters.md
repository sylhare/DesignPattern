---
id: hexagonal-ports-adapters
title: Hexagonal Architecture (Ports and Adapters)
sidebar_label: Hexagonal Architecture
description: Hexagonal / Ports and Adapters architecture breakdown, inward dependency rule, and polyglot reference implementations in TypeScript, Go, Python, and Java.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Hexagonal Architecture (Ports & Adapters)

**Hexagonal Architecture**, conceived by Alistair Cockburn,
isolates core application domain logic from external infrastructure concerns (databases, UI frameworks,
external web APIs). 

All interaction with the domain flows through **Ports** (interfaces),
which are satisfied by **Adapters** (concrete implementations).


## Problem Solved & Intent

In traditional layered architectures, domain entities often depend directly on persistence frameworks (e.g. ORM models),
HTTP controllers, or third-party service SDKs. This tight coupling creates:
- **Fragile Tests**: Testing core business rules requires standing up external databases, Docker containers, or complex mock hierarchies.
- **Framework Lock-In**: Upgrading or swapping an ORM, messaging transport, or HTTP server breaks core domain models.
- **Leaky Domain Logic**: Persistence details (table schemas, lazy loading quirks) contaminate business calculations.

Hexagonal Architecture solves this by inverting all dependencies:
1. **Domain Isolation**: Domain entities and use cases contain zero external framework imports.
2. **Ports as Inward Contracts**: The domain defines driven ports (interfaces) for what it requires from the outside world.
3. **Plug-and-Play Adapters**: Concrete adapters satisfy port contracts without the domain ever knowing their implementation details.

```mermaid
flowchart LR
    subgraph DrivingAdapters ["Driving / Primary Adapters (Inbound)"]
        UI[Web UI / REST API]
        CLI[CLI Commands]
        Tests[Integration Tests]
    end

    subgraph Hexagon ["Hexagonal Core Boundary"]
        subgraph InPorts ["Driving Ports (Use Cases)"]
            InPort["RegisterUserUseCase / TransferService"]
        end

        subgraph DomainCore ["Domain Core (Pure Business Logic)"]
            Entities["Entities / Aggregates\n(User, Account, Order)"]
            ValueObjects["Value Objects & Invariants"]
        end

        subgraph OutPorts ["Driven Ports (Interfaces)"]
            RepoPort["UserRepository / AccountRepository"]
            NotifyPort["NotificationService / PaymentPort"]
        end
    end

    subgraph DrivenAdapters ["Driven / Secondary Adapters (Outbound)"]
        DB[(PostgreSQL / In-Memory Repo)]
        Mailer[SendGrid / SMTP Mailer]
        Gateway[Stripe / Payment Gateway]
    end

    UI --> InPort
    CLI --> InPort
    Tests --> InPort
    InPort --> DomainCore
    DomainCore --> OutPorts
    RepoPort -.->|implemented by| DB
    NotifyPort -.->|implemented by| Mailer
    NotifyPort -.->|implemented by| Gateway
```


## Architectural Layers

### 1. Domain Core
- **Contains**: Pure entities, domain errors, and business invariants.
- **Dependencies**: Zero external dependencies (no ORM imports, no HTTP frameworks, no database drivers).

### 2. Ports (Contracts)
- **Driving Ports (Inbound)**: Interfaces exposing use cases to external actors (e.g., `RegisterUserUseCase`, `TransferService`).
- **Driven Ports (Outbound)**: Interfaces declared by the domain core requiring external capabilities (e.g., `UserRepository`, `PaymentPort`, `NotificationService`).

### 3. Adapters (Implementations)
- **Driving Adapters**: Translate user or system input into calls to driving ports (e.g., Express controllers, REST handlers).
- **Driven Adapters**: Implement driven ports to interact with third-party tools (e.g., `InMemoryUserRepository`, `PostgresAccountRepository`, `StripePaymentAdapter`).


## The Inward Dependency Rule

> **Rule:** Code dependencies must point strictly **inward**. 

Adapters depend on Ports; Ports define domain needs; Domain Core depends on nothing external.

```escalidraw
{
  "elements": [
    {
      "id": "hex_banner",
      "type": "rectangle",
      "x": 20,
      "y": 20,
      "width": 700,
      "height": 45,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "hex_banner_text",
      "type": "text",
      "x": 20,
      "y": 32,
      "width": 700,
      "height": 25,
      "text": "Dependencies Point Strictly Inward",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "hex_adapters",
      "type": "rectangle",
      "x": 20,
      "y": 85,
      "width": 200,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#f1f3f5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "hex_adapters_text",
      "type": "text",
      "x": 20,
      "y": 100,
      "width": 200,
      "height": 40,
      "text": "Adapters\n(Outer Ring)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "hex_arr_1",
      "type": "arrow",
      "x": 220,
      "y": 120,
      "width": 50,
      "height": 0,
      "points": [[0, 0], [50, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "hex_ports",
      "type": "rectangle",
      "x": 270,
      "y": 85,
      "width": 200,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#d0ebff",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "hex_ports_text",
      "type": "text",
      "x": 270,
      "y": 100,
      "width": 200,
      "height": 40,
      "text": "Ports\n(Boundary Interfaces)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "hex_arr_2",
      "type": "arrow",
      "x": 470,
      "y": 120,
      "width": 50,
      "height": 0,
      "points": [[0, 0], [50, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "hex_domain",
      "type": "rectangle",
      "x": 520,
      "y": 85,
      "width": 200,
      "height": 70,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#b2f2bb",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "hex_domain_text",
      "type": "text",
      "x": 520,
      "y": 100,
      "width": 200,
      "height": 40,
      "text": "Domain Core\n(Inner Kernel)",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```


## When to Use & When NOT to Use

### When to Use
- **Rich Business Domains**: Enterprise applications with complex business rules, multiple data stores, or evolving third-party integration needs.
- **Long-Lived Core Applications**: Systems where databases, external vendor APIs, or communication protocols are likely to change over time without altering core business rules.
- **High Testability Mandates**: Projects requiring fast, deterministic in-memory unit testing of use cases and entities without spinning up databases or HTTP mocks.

### When NOT to Use
- **Simple CRUD Applications**: Flat data-entry applications where services merely pass database rows to HTTP responses (adds unnecessary interface indirection).
- **Rapid Prototyping / MVPs**: Time-sensitive exploratory proof-of-concept projects where domain boundaries are not yet understood.


## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

#### Inbound Use Case & Outbound Ports

```typescript
// ports/user-repository.port.ts
export interface UserRepository {
  findById(id: string): Promise<User | null>;
  findByEmail(email: string): Promise<User | null>;
  save(user: User): Promise<void>;
}

// application/register-user.usecase.ts
export class RegisterUserUseCase {
  constructor(
    private readonly userRepository: UserRepository,
    private readonly notificationService: NotificationService
  ) {}

  async execute(command: RegisterUserCommand): Promise<User> {
    const existing = await this.userRepository.findByEmail(command.email);
    if (existing) {
      throw new Error(`User with email ${command.email} already exists`);
    }

    const user = new User(command);
    await this.userRepository.save(user);
    await this.notificationService.sendWelcomeNotification(user);
    return user;
  }
}
```

</TabItem>
<TabItem value="go" label="Go">

#### Domain Entity & Application Service

```go
// domain/account.go
type Account struct {
    ID      string
    Owner   string
    Balance float64
}

func (a *Account) Withdraw(amount float64) error {
    if amount <= 0 { return ErrInvalidAmount }
    if a.Balance < amount { return ErrInsufficientFunds }
    a.Balance -= amount
    return nil
}

// application/transfer_service.go
type TransferService struct {
    repo ports.AccountRepository
}

func (s *TransferService) Transfer(ctx context.Context, fromID, toID string, amount float64) error {
    from, err := s.repo.FindByID(ctx, fromID)
    if err != nil { return err }
    to, err := s.repo.FindByID(ctx, toID)
    if err != nil { return err }

    if err := from.Withdraw(amount); err != nil { return err }
    if err := to.Deposit(amount); err != nil { return err }

    if err := s.repo.Save(ctx, from); err != nil { return err }
    return s.repo.Save(ctx, to)
}
```

</TabItem>
<TabItem value="python" label="Python">

#### Domain, Port, and In-Memory Adapter

```python
# ports.py
class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> None: raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str) -> Optional[User]: raise NotImplementedError

# adapters.py
class InMemoryUserRepository(UserRepository):
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.id] = user

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)
```

</TabItem>
<TabItem value="java" label="Java">

#### Domain Entity & Outbound Port

```java
// PaymentPort.java (Driven Port)
public interface PaymentPort {
    boolean processPayment(String orderId, double amount);
}

// OrderService.java (Use Case)
public class OrderService {
    private final OrderRepository orderRepository;
    private final PaymentPort paymentPort;

    public Order processOrderPayment(String orderId) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new IllegalArgumentException("Order not found: " + orderId));

        boolean success = paymentPort.processPayment(order.getId(), order.getAmount());
        if (!success) {
            throw new IllegalStateException("Payment failed for order: " + orderId);
        }

        order.markPaid();
        return orderRepository.save(order);
    }
}
```

</TabItem>
</Tabs>

### Source & Test Files on GitHub

| Language       | Domain / Use Case                                                                                                                                                                                                                                                                                                          | Ports & Adapters                                                                                                                                                                                                                                                                                                                                              | Tests                                                                                                                                                                               |
| :------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **TypeScript** | [`user.ts`][1], [`register-user.usecase.ts`][2]                  | [`user-repository.port.ts`][3], [`in-memory-user-repository.adapter.ts`][4] | [`hexagonal.test.ts`][5]                                       |
| **Go**         | [`account.go`][6], [`transfer_service.go`][7]                                      | [`account_repository.go`][8], [`memory_repo.go`][9]                                                                 | [`hexagonal_test.go`][10]                                               |
| **Python**     | [`domain.py`][11], [`service.py`][12]                                     | [`ports.py`][13], [`adapters.py`][14]                                                                        | [`test_architectures.py`][15]                                                         |
| **Java**       | [`Order.java`][16], [`OrderService.java`][17] | [`PaymentPort.java`][18], [`InMemoryOrderRepository.java`][19]  | [`HexagonalArchitectureTest.java`][20] |


## Further Reading & References

- [Alistair Cockburn, Hexagonal Architecture (Ports and Adapters)][21]
- Robert C. Martin, *Clean Architecture: A Craftsman's Guide to Software Structure and Design* (Prentice Hall, 2017)
- [Martin Fowler, PresentationDomainDataLayering][22]

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/domain/user.ts
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/application/register-user.usecase.ts
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/ports/user-repository.port.ts
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/adapters/in-memory-user-repository.adapter.ts
[5]: https://github.com/sylhare/DesignPattern/blob/master/examples/typescript/src/architectures/hexagonal/hexagonal.test.ts
[6]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/domain/account.go
[7]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/application/transfer_service.go
[8]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/ports/account_repository.go
[9]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/adapters/memory_repo.go
[10]: https://github.com/sylhare/DesignPattern/blob/master/examples/go/pkg/architectures/hexagonal/hexagonal_test.go
[11]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/hexagonal/domain.py
[12]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/hexagonal/service.py
[13]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/hexagonal/ports.py
[14]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/hexagonal/adapters.py
[15]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/tests/test_architectures.py
[16]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/architectures/hexagonal/Order.java
[17]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/architectures/hexagonal/OrderService.java
[18]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/architectures/hexagonal/PaymentPort.java
[19]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/main/java/com/designpattern/architectures/hexagonal/InMemoryOrderRepository.java
[20]: https://github.com/sylhare/DesignPattern/blob/master/examples/java/src/test/java/com/designpattern/architectures/HexagonalArchitectureTest.java
[21]: https://alistair.cockburn.us/hexagonal-architecture/
[22]: https://martinfowler.com/bliki/PresentationDomainDataLayering.html
