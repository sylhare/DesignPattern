---
id: hexagonal-ports-adapters
title: Hexagonal Architecture (Ports and Adapters)
sidebar_label: Hexagonal Architecture
description: Hexagonal / Ports and Adapters architecture breakdown, inward dependency rule, and polyglot reference implementations in TypeScript, Go, Python, and Java.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Hexagonal Architecture (Ports & Adapters)

**Hexagonal Architecture**, conceived by Alistair Cockburn, isolates core application domain logic from external infrastructure concerns (databases, UI frameworks, external web APIs). 

All interaction with the domain flows through **Ports** (interfaces), which are satisfied by **Adapters** (concrete implementations).

---

## Problems Solved & Intent

In traditional layered architectures, domain entities often depend directly on persistence frameworks (e.g. ORM models), HTTP controllers, or third-party service SDKs. This tight coupling creates:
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

---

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

---

## The Inward Dependency Rule

> **Rule:** Code dependencies must point strictly **inward**. 

Adapters depend on Ports; Ports define domain needs; Domain Core depends on nothing external.

```mermaid
flowchart RL
    Adapters["Adapters (Outer Ring)"] --> Ports["Ports (Boundary)"]
    Ports --> Domain["Domain Core (Inner Kernel)"]
```

---

## When to Use & When NOT to Use

### When to Use
- **Rich Business Domains**: Enterprise applications with complex business rules, multiple data stores, or evolving third-party integration needs.
- **Long-Lived Core Applications**: Systems where databases, external vendor APIs, or communication protocols are likely to change over time without altering core business rules.
- **High Testability Mandates**: Projects requiring fast, deterministic in-memory unit testing of use cases and entities without spinning up databases or HTTP mocks.

### When NOT to Use
- **Simple CRUD Applications**: Flat data-entry applications where services merely pass database rows to HTTP responses (adds unnecessary interface indirection).
- **Rapid Prototyping / MVPs**: Time-sensitive exploratory proof-of-concept projects where domain boundaries are not yet understood.

---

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
