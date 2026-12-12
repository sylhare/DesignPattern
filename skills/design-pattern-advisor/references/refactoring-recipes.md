# Step-by-Step Refactoring Recipes

This guide provides deterministic, step-by-step refactoring recipes to safely transform smelly legacy code into clean, pattern-oriented architectures without regressions.

Each recipe follows a strict 5-stage protocol:
1. **Trigger & Smell Addressed**
2. **Prerequisites & Invariant Lock** (Characterization tests)
3. **Mechanical Step-by-Step Transformation**
4. **Before vs. After Code Transformation**
5. **Safety Checks & Rollback Triggers**

---

## Recipe 1: Replace Conditional with Strategy / Polymorphism

### 1. Trigger & Smell Addressed
- **Smell**: Long Method, Cyclomatic Complexity, Divergent Change.
- **Trigger**: A large `switch` or `if-else` ladder checks an object's type, status, or mode to select one of several algorithm variants.

### 2. Prerequisites & Invariant Lock
- Create a parameterized **characterization test** suite covering every branch of the conditional with expected inputs and outputs.
- Verify 100% branch coverage on the target method before modifying code.

### 3. Mechanical Transformation Steps
1. **Define Strategy Interface**: Create a new interface or protocol (e.g., `PaymentStrategy`) declaring the variant algorithm signature.
2. **Extract First Branch**: Create a concrete class implementing the interface for one branch (e.g., `CreditCardPaymentStrategy`). Move the branch body into its method.
3. **Inject Strategy / Factory Registry**: In the host class, instantiate or look up the strategy and delegate execution to it for that specific branch.
4. **Run Characterization Tests**: Verify all tests pass.
5. **Migrate Remaining Branches**: Progressively extract the remaining branches into dedicated strategy classes (`PayPalPaymentStrategy`, `CryptoPaymentStrategy`).
6. **Eliminate Conditional**: Replace the entire `switch/if-else` block with a direct lookup in a strategy map/registry followed by `strategy.execute()`.

### 4. Code Transformation

#### Before
```typescript
class PaymentProcessor {
  public process(type: string, amount: number, details: any): boolean {
    if (type === "CREDIT_CARD") {
      console.log(`Charging $${amount} via Stripe API with card ${details.cardNumber}`);
      return true;
    } else if (type === "PAYPAL") {
      console.log(`Redirecting to PayPal for $${amount} with email ${details.paypalEmail}`);
      return true;
    } else if (type === "CRYPTO") {
      console.log(`Verifying blockchain transaction for $${amount} on wallet ${details.walletAddress}`);
      return true;
    }
    throw new Error(`Unsupported payment type: ${type}`);
  }
}
```

#### After
```typescript
export interface PaymentStrategy {
  pay(amount: number, details: any): boolean;
}

export class CreditCardStrategy implements PaymentStrategy {
  public pay(amount: number, details: any): boolean {
    console.log(`Charging $${amount} via Stripe API with card ${details.cardNumber}`);
    return true;
  }
}

export class PayPalStrategy implements PaymentStrategy {
  public pay(amount: number, details: any): boolean {
    console.log(`Redirecting to PayPal for $${amount} with email ${details.paypalEmail}`);
    return true;
  }
}

export class CryptoStrategy implements PaymentStrategy {
  public pay(amount: number, details: any): boolean {
    console.log(`Verifying blockchain transaction for $${amount} on wallet ${details.walletAddress}`);
    return true;
  }
}

export class PaymentProcessor {
  private readonly strategies: Map<string, PaymentStrategy> = new Map();

  public register(type: string, strategy: PaymentStrategy): void {
    this.strategies.set(type, strategy);
  }

  public process(type: string, amount: number, details: any): boolean {
    const strategy = this.strategies.get(type);
    if (!strategy) {
      throw new Error(`Unsupported payment type: ${type}`);
    }
    return strategy.pay(amount, details);
  }
}
```

### 5. Safety Checks & Rollback Triggers
- If adding a new strategy requires modifying the host class logic, you broke the Open-Closed Principle.
- If existing unit tests fail on edge case inputs, roll back to the last extracted branch and verify null/undefined checks.

---

## Recipe 2: Introduce Parameter Object & Builder

### 2.1 Trigger & Smell Addressed
- **Smell**: Long Parameter List, Primitive Obsession.
- **Trigger**: Methods or constructors with > 4 parameters, especially consecutive booleans or strings.

### 2.2 Prerequisites & Invariant Lock
- Identify all call sites across the codebase using language server references (`dev-mcp_lsp references`).
- Document required vs optional parameters and any validation invariants.

### 2.3 Mechanical Transformation Steps
1. **Declare Parameter / Configuration Object**: Create a dedicated class or struct containing all parameter fields.
2. **Implement Builder**: Add a fluent Builder class with chained setter methods and a `build()` method validating all invariants.
3. **Add Overload to Host**: In the host class/method, add an overload that accepts the Parameter Object or Builder.
4. **Migrate Call Sites**: Progressively update callers to construct arguments using the Builder.
5. **Deprecate & Remove Positional Signature**: Once all callers use the Builder, delete the old positional method.

### 2.4 Code Transformation

#### Before
```python
def create_http_server(
    host: str,
    port: int,
    use_tls: bool,
    cert_path: str | None,
    key_path: str | None,
    max_connections: int,
    timeout_seconds: int,
    enable_cors: bool,
) -> Server:
    # 8 positional parameters - easy to swap port and timeout or boolean flags
    ...
```

#### After
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 8080
    use_tls: bool = False
    cert_path: str | None = None
    key_path: str | None = None
    max_connections: int = 1000
    timeout_seconds: int = 30
    enable_cors: bool = False

class ServerConfigBuilder:
    def __init__(self, host: str = "127.0.0.1", port: int = 8080) -> None:
        self._config = {"host": host, "port": port}

    def with_tls(self, cert_path: str, key_path: str) -> "ServerConfigBuilder":
        self._config["use_tls"] = True
        self._config["cert_path"] = cert_path
        self._config["key_path"] = key_path
        return self

    def max_connections(self, count: int) -> "ServerConfigBuilder":
        self._config["max_connections"] = count
        return self

    def build(self) -> ServerConfig:
        if self._config.get("use_tls") and not self._config.get("cert_path"):
            raise ValueError("TLS requires valid cert_path")
        return ServerConfig(**self._config)

def create_http_server(config: ServerConfig) -> Server:
    ...
```

---

## Recipe 3: Decouple via Ports & Adapters (Hexagonal Architecture)

### 3.1 Trigger & Smell Addressed
- **Smell**: Leaky Persistence Abstraction, Divergent Change, Untestable Business Logic.
- **Trigger**: Domain services directly call SQL databases, AWS S3 SDKs, or external HTTP clients inside business algorithms.

### 3.2 Prerequisites & Invariant Lock
- Map out the exact data inputs and outputs needed by the domain method (pure domain entities/DTOs, not ORM/SDK types).
- Create characterization tests using in-memory stubs.

### 3.3 Mechanical Transformation Steps
1. **Define Driving/Driven Port Interface in Domain**: Inside the domain module, declare an interface representing the external capability (e.g., `OrderRepositoryPort`, `PaymentGatewayPort`). Use only domain types.
2. **Implement Infrastructure Adapter**: In the infrastructure module, implement the Port interface wrapping the concrete third-party SDK or database driver.
3. **Refactor Domain Service Constructor**: Invert the dependency by accepting the Port interface via constructor injection.
4. **Wire Composition Root**: In your application entry point or DI container, instantiate the concrete Adapter and inject it into the Domain Service.
5. **Add Pure Unit Test**: Write a blazing-fast unit test running against an in-memory fake implementation of the Port.

### 3.4 Code Transformation

#### Before
```go
type OrderService struct {
    db *sql.DB // Direct SQL DB dependency inside business domain!
}

func (s *OrderService) CompleteOrder(orderID string) error {
    row := s.db.QueryRow("SELECT total, status FROM orders WHERE id = $1", orderID)
    // Business logic mixed with SQL error handling...
    _, err := s.db.Exec("UPDATE orders SET status = 'COMPLETED' WHERE id = $1", orderID)
    return err
}
```

#### After
```go
// Domain Layer: Pure Port Definition & Pure Domain Logic
type OrderRepository interface {
    FindByID(ctx context.Context, id string) (*Order, error)
    Save(ctx context.Context, order *Order) error
}

type OrderService struct {
    repo OrderRepository // Inverted dependency
}

func (s *OrderService) CompleteOrder(ctx context.Context, orderID string) error {
    order, err := s.repo.FindByID(ctx, orderID)
    if err != nil {
        return err
    }
    if err := order.MarkComplete(); err != nil {
        return err
    }
    return s.repo.Save(ctx, order)
}

// Infrastructure Layer: Driven Adapter (SQL Implementation)
type PostgresOrderRepository struct {
    db *sql.DB
}

func (r *PostgresOrderRepository) FindByID(ctx context.Context, id string) (*Order, error) {
    // SQL querying and mapping to domain *Order
    return &Order{}, nil
}

func (r *PostgresOrderRepository) Save(ctx context.Context, order *Order) error {
    // SQL update logic
    return nil
}
```

---

## Recipe 4: Wrap with Decorator (Cross-Cutting Concerns)

### 4.1 Trigger & Smell Addressed
- **Smell**: Divergent Change, Code Duplication, Feature Envy.
- **Trigger**: Methods repeat identical timing, logging, caching, or retry blocks wrapping core business actions.

### 4.2 Prerequisites & Invariant Lock
- Ensure the target service implements a clear interface. If not, extract an interface first (`Extract Interface`).
- Verify tests assert both successful return values and expected exceptions.

### 4.3 Mechanical Transformation Steps
1. **Extract Service Interface**: Ensure both service and decorator implement the same interface (e.g., `UserRepository`).
2. **Create Decorator Base / Wrapper**: Create a wrapper class that accepts the interface in its constructor and forwards all calls by default.
3. **Implement Specialized Decorators**:
   - `LoggingUserRepositoryDecorator`: logs arguments and execution duration.
   - `CachingUserRepositoryDecorator`: checks cache before delegating.
   - `RetryUserRepositoryDecorator`: retries on transient errors.
4. **Compose at Assembly Root**: Wrap the base instance with decorators at startup:
   `new LoggingDecorator(new CachingDecorator(new SqlUserRepository()))`.
5. **Strip Boilerplate from Core Service**: Delete logging, caching, and retry logic from the core business service.

---

## Recipe 5: Extract Command for Undo/Redo & Deferred Execution

### 5.1 Trigger & Smell Addressed
- **Smell**: Inappropriate Intimacy, Long Method.
- **Trigger**: UI or controller components directly mutate state across various services, making undo/redo, action queuing, or audit logging impossible.

### 5.2 Prerequisites & Invariant Lock
- Ensure state mutations can be inverted (e.g., insert vs delete, increment vs decrement).
- Ensure commands capture all required state at time of creation (immutable parameters).

### 5.3 Mechanical Transformation Steps
1. **Define Command Interface**:
   ```typescript
   interface Command {
     execute(): Promise<void>;
     undo(): Promise<void>;
   }
   ```
2. **Create Concrete Command**: Encapsulate the target receiver and parameters inside the command class.
3. **Introduce Command Invoker / History Manager**: Maintain an execution stack for undo/redo history.
4. **Replace Direct Invocations**: Dispatch commands through the invoker instead of calling service methods directly.

---

## Recipe 6: Extract Facade from God Class / Entangled Subsystems

### 6.1 Trigger & Smell Addressed
- **Smell**: God Class, Inappropriate Intimacy.
- **Trigger**: External callers instantiate and orchestrate 5+ internal subsystem classes in delicate, error-prone sequences.

### 6.2 Prerequisites & Invariant Lock
- Document the 2–3 primary workflows that 90% of callers perform.
- Write an integration test executing that sequence against the subsystem.

### 6.3 Mechanical Transformation Steps
1. **Create Facade Class**: Define a clean, high-level API with descriptive names matching client intent (e.g., `VideoEncoderFacade.convert(source, targetFormat)`).
2. **Move Orchestration Logic**: Move the multi-step subsystem instantiation and call sequence into the Facade.
3. **Redirect Clients**: Update client classes to call the Facade instead of individual subsystem components.
4. **Encapsulate Subsystem Visibility**: If supported by the language (package-private in Java/Go, private modules in Rust/TS), restrict direct access to subsystem internals.

---

## Recipe 7: Decouple via Observer / Event Dispatcher

### 7.1 Trigger & Smell Addressed
- **Smell**: Shotgun Surgery, Divergent Change.
- **Trigger**: A core entity or service directly calls 5 different notification, analytics, billing, and audit services whenever its status changes.

### 7.2 Prerequisites & Invariant Lock
- Define an immutable Domain Event structure containing the entity ID, change timestamp, and relevant state payload.
- Ensure characterization tests verify that notifications and secondary side-effects still occur.

### 7.3 Mechanical Transformation Steps
1. **Define Event Contract**: Create a type-safe event class/struct (e.g., `UserRegisteredEvent`).
2. **Introduce Event Dispatcher**: Create or inject an event publisher/bus.
3. **Extract Handlers**: Convert each secondary service call into an independent event listener:
   - `SendWelcomeEmailListener`
   - `TrackAnalyticsListener`
   - `ProvisionWorkspaceListener`
4. **Publish Event**: In the core service, replace the 5 direct calls with a single `dispatcher.publish(event)`.
5. **Verify Extensibility**: Add a new secondary action by simply registering a new listener, verifying zero edits to the core service.

---

## Recipe 8: Replace Subclassing with Composition (Bridge / Strategy)

### 8.1 Trigger & Smell Addressed
- **Smell**: Inappropriate Intimacy, Fragile Base Class.
- **Trigger**: Deep inheritance trees with subclass combinations like `WindowsFileLogger`, `LinuxFileLogger`, `WindowsDbLogger`, `LinuxDbLogger`.

### 8.2 Prerequisites & Invariant Lock
- Identify the orthogonal axes of variation (e.g., Platform vs Output Destination).
- Ensure all subclasses can be tested against the base class behavior.

### 8.3 Mechanical Transformation Steps
1. **Separate Dimensions**: Identify Abstraction (e.g., `Logger`) vs Implementation (e.g., `LogSink`).
2. **Define Implementation Interface**: Declare `LogSink` with `write(message)`.
3. **Create Concrete Sinks**: Implement `FileSink`, `DatabaseSink`, `ConsoleSink`.
4. **Inject Implementation into Abstraction**: Let `Logger` receive `LogSink` in constructor.
5. **Delete Combinatorial Subclasses**: Replace `WindowsFileLogger` with `Logger(fileSink, windowsFormatter)`.
