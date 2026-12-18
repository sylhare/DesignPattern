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
- Identify all call sites across the codebase using `Grep` or IDE/LSP symbol references.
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

### 2.5 Safety Checks & Rollback Triggers
- Verify every call site migrated to `ServerConfig` produces identical runtime defaults (especially boolean flags like `use_tls` and `enable_cors`).
- **Rollback Trigger**: If partial migration leaves ambiguous overloads or `build()` rejects valid legacy configurations, revert call-site edits and tighten characterization tests on default values.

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

### 3.5 Safety Checks & Rollback Triggers
- Verify domain packages have zero imports of database drivers, ORM packages, or HTTP frameworks (DIP check; see `docs/docs/architectures/hexagonal-ports-adapters.md`).
- **Rollback Trigger**: If transaction boundaries split across multiple repository calls cause partial writes, restore the transactional unit-of-work boundary inside the adapter before re-extracting.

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

### 4.4 Code Transformation

#### Before
```typescript
class SqlUserRepository {
  private cache = new Map<string, User>();

  public async findById(id: string): Promise<User | null> {
    const start = Date.now();
    if (this.cache.has(id)) {
      console.log(`Cache hit for ${id} in ${Date.now() - start}ms`);
      return this.cache.get(id)!;
    }
    const user = await this.queryDatabase(id);
    if (user) this.cache.set(id, user);
    console.log(`DB query for ${id} in ${Date.now() - start}ms`);
    return user;
  }

  private async queryDatabase(id: string): Promise<User | null> {
    return null; // SQL query
  }
}
```

#### After
```typescript
interface UserRepository {
  findById(id: string): Promise<User | null>;
}

class SqlUserRepository implements UserRepository {
  public async findById(id: string): Promise<User | null> {
    return null; // Pure SQL query only
  }
}

class CachingUserRepository implements UserRepository {
  private cache = new Map<string, User>();
  constructor(private readonly inner: UserRepository) {}

  public async findById(id: string): Promise<User | null> {
    if (this.cache.has(id)) return this.cache.get(id)!;
    const user = await this.inner.findById(id);
    if (user) this.cache.set(id, user);
    return user;
  }
}

class LoggingUserRepository implements UserRepository {
  constructor(private readonly inner: UserRepository) {}

  public async findById(id: string): Promise<User | null> {
    const start = Date.now();
    const result = await this.inner.findById(id);
    console.log(`findById(${id}) took ${Date.now() - start}ms`);
    return result;
  }
}

// Composed at startup:
// const repo = new LoggingUserRepository(new CachingUserRepository(new SqlUserRepository()));
```

### 4.5 Safety Checks & Rollback Triggers
- Verify decorator stacking order matches intended semantics (e.g., `Logging -> Caching -> Retry -> DB`, not `Retry -> Caching`).
- Verify exceptions propagate identically without being swallowed by wrappers.
- **Rollback Trigger**: If stack depth degrades latency or debugging traces become opaque, collapse single-use decorators back into middleware or inline hooks.

---

## Recipe 5: Extract Command for Undo/Redo & Deferred Execution

### 5.1 Trigger & Smell Addressed
- **Smell**: Inappropriate Intimacy, Long Method.
- **Trigger**: UI or controller components directly mutate state across various services, making undo/redo, action queuing, or audit logging impossible.

### 5.2 Prerequisites & Invariant Lock
- Ensure state mutations can be inverted (e.g., insert vs delete, increment vs decrement).
- Ensure commands capture all required state at time of creation (immutable parameters).

### 5.3 Mechanical Transformation Steps
1. **Define Command Interface**: Declare `execute()` and `undo()` methods.
2. **Create Concrete Command**: Encapsulate the target receiver and parameters inside the command class.
3. **Introduce Command Invoker / History Manager**: Maintain an execution stack for undo/redo history.
4. **Replace Direct Invocations**: Dispatch commands through the invoker instead of calling service methods directly.

### 5.4 Code Transformation

#### Before
```typescript
class DocumentController {
  constructor(private readonly doc: TextDocument) {}

  public onInsertText(position: number, text: string): void {
    // Direct mutation: no undo history, no audit log, no queuing
    this.doc.insert(position, text);
  }
}
```

#### After
```typescript
interface Command {
  execute(): void;
  undo(): void;
}

class InsertTextCommand implements Command {
  constructor(
    private readonly doc: TextDocument,
    private readonly position: number,
    private readonly text: string
  ) {}

  public execute(): void {
    this.doc.insert(this.position, this.text);
  }

  public undo(): void {
    this.doc.delete(this.position, this.text.length);
  }
}

class CommandHistory {
  private readonly stack: Command[] = [];

  public dispatch(cmd: Command): void {
    cmd.execute();
    this.stack.push(cmd);
  }

  public undoLast(): void {
    this.stack.pop()?.undo();
  }
}
```

### 5.5 Safety Checks & Rollback Triggers
- Test idempotency and round-trip invariants: `execute()` followed by `undo()` must restore exact prior state.
- Bound history stack size to prevent unbounded memory growth in long-running sessions.
- **Rollback Trigger**: If side effects cannot be reliably inverted (e.g., external HTTP webhooks already sent), abort Command undo and switch to Saga/compensating actions or Memento snapshots.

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

### 6.4 Code Transformation

#### Before
```go
// Every caller manually orchestrates 4 subsystem types in a fragile sequence
func HandleUpload(raw []byte) ([]byte, error) {
    demuxer := NewDemuxer()
    stream, err := demuxer.Extract(raw)
    if err != nil { return nil, err }
    codec := NewH264Codec()
    encoded, err := codec.Encode(stream)
    if err != nil { return nil, err }
    muxer := NewMP4Muxer()
    return muxer.Package(encoded)
}
```

#### After
```go
type VideoEncoderFacade struct {
    demuxer *Demuxer
    codec   *H264Codec
    muxer   *MP4Muxer
}

func NewVideoEncoderFacade() *VideoEncoderFacade {
    return &VideoEncoderFacade{
        demuxer: NewDemuxer(),
        codec:   NewH264Codec(),
        muxer:   NewMP4Muxer(),
    }
}

func (f *VideoEncoderFacade) ConvertToMP4(raw []byte) ([]byte, error) {
    stream, err := f.demuxer.Extract(raw)
    if err != nil { return nil, err }
    encoded, err := f.codec.Encode(stream)
    if err != nil { return nil, err }
    return f.muxer.Package(encoded)
}
```

### 6.5 Safety Checks & Rollback Triggers
- Ensure the Facade only delegates and coordinates—never add core business logic or state directly into the Facade.
- Verify advanced callers still have an escape hatch if they legitimately need low-level tuning.
- **Rollback Trigger**: If the Facade accumulates >15 methods or starts growing conditional flags for every caller, split it into role-specific facades (ISP) or roll back to direct subsystem injection.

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

### 7.4 Code Transformation

#### Before
```python
class RegistrationService:
    def __init__(self, mailer, analytics, billing, audit) -> None:
        self._mailer = mailer
        self._analytics = analytics
        self._billing = billing
        self._audit = audit

    def register(self, user_id: str, email: str) -> None:
        # Tightly coupled to 4 downstream services
        self._mailer.send_welcome(email)
        self._analytics.track("user_registered", user_id)
        self._billing.create_customer(user_id)
        self._audit.log(f"Registered {user_id}")
```

#### After
```python
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class UserRegisteredEvent:
    user_id: str
    email: str

class EventDispatcher:
    def __init__(self) -> None:
        self._handlers: list[Callable[[UserRegisteredEvent], None]] = []

    def subscribe(self, handler: Callable[[UserRegisteredEvent], None]) -> None:
        self._handlers.append(handler)

    def publish(self, event: UserRegisteredEvent) -> None:
        for handler in self._handlers:
            handler(event)

class RegistrationService:
    def __init__(self, dispatcher: EventDispatcher) -> None:
        self._dispatcher = dispatcher

    def register(self, user_id: str, email: str) -> None:
        self._dispatcher.publish(UserRegisteredEvent(user_id=user_id, email=email))
```

### 7.5 Safety Checks & Rollback Triggers
- Verify listener failure isolation: one failing listener must not silently corrupt state or drop unrelated listeners unless atomic rollback is required.
- Verify unsubscribe/lifecycle cleanup to prevent lapsed-listener memory leaks.
- **Rollback Trigger**: If listeners require strict execution ordering or synchronous return values from each other, revert to an explicit orchestrator/Chain of Responsibility.

---

## Recipe 8: Replace Subclassing with Composition (Bridge / Strategy)

### 8.1 Trigger & Smell Addressed
- **Smell**: Inappropriate Intimacy, Fragile Base Class, LSP Violation.
- **Trigger**: Deep inheritance trees with subclass combinations like `WindowsFileLogger`, `LinuxFileLogger`, `WindowsDbLogger`, `LinuxDbLogger`.

### 8.2 Prerequisites & Invariant Lock
- Identify the orthogonal axes of variation (e.g., Platform/Formatter vs Output Destination).
- Ensure all subclasses can be tested against the base class behavior.

### 8.3 Mechanical Transformation Steps
1. **Separate Dimensions**: Identify Abstraction (e.g., `Logger`) vs Implementation (e.g., `LogSink`).
2. **Define Implementation Interface**: Declare `LogSink` with `write(message)`.
3. **Create Concrete Sinks**: Implement `FileSink`, `DatabaseSink`, `ConsoleSink`.
4. **Inject Implementation into Abstraction**: Let `Logger` receive `LogSink` in constructor.
5. **Delete Combinatorial Subclasses**: Replace `WindowsFileLogger` with `Logger(fileSink, windowsFormatter)`.

### 8.4 Code Transformation

#### Before
```java
// Cartesian explosion: 2 platforms x 2 sinks = 4 subclasses (grows as M * N)
abstract class BaseLogger {
    abstract void log(String message);
}

class WindowsFileLogger extends BaseLogger {
    void log(String msg) { /* CRLF format + write to file */ }
}

class LinuxFileLogger extends BaseLogger {
    void log(String msg) { /* LF format + write to file */ }
}

class WindowsDbLogger extends BaseLogger {
    void log(String msg) { /* CRLF format + insert into DB */ }
}

class LinuxDbLogger extends BaseLogger {
    void log(String msg) { /* LF format + insert into DB */ }
}
```

#### After
```java
interface LogSink {
    void write(String formattedMessage);
}

interface LogFormatter {
    String format(String message);
}

class Logger {
    private final LogSink sink;
    private final LogFormatter formatter;

    Logger(LogSink sink, LogFormatter formatter) {
        this.sink = sink;
        this.formatter = formatter;
    }

    public void log(String message) {
        sink.write(formatter.format(message));
    }
}

// Composed linearly (M + N classes instead of M * N):
// new Logger(new FileSink(), new WindowsFormatter());
```

### 8.5 Safety Checks & Rollback Triggers
- Verify Liskov Substitution Principle (LSP): every `LogSink` and `LogFormatter` implementation honors its contract without throwing `UnsupportedOperationException`.
- Verify all former subclass callers migrate cleanly to the composed constructor.
- **Rollback Trigger**: If only one axis actually varies (e.g., only one sink will ever exist), collapse the unused interface to avoid Speculative Generality (YAGNI).

---

## Repository References
- Pattern documentation: `docs/docs/patterns/` and `docs/docs/architectures/`
- End-to-end synergy example: `docs/docs/synergies/order-fulfillment-engine.md`
- Reference implementations: `examples/go/pkg/`, `examples/java/src/main/java/com/designpattern/`, `examples/kotlin/src/main/kotlin/com/designpattern/`, `examples/python/src/design_patterns/`, `examples/rust/src/`, `examples/typescript/src/`
