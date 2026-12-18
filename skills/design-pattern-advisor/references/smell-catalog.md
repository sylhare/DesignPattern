# Code Smell & Anti-Pattern Diagnostic Catalog

This reference catalog defines the primary structural code smells, their quantitative detection thresholds, underlying root causes, matching design pattern remedies, and before/after code transformations.

---

## 1. God Class / Large Class (Brain Class)

### Definition & Symptoms
A single monolithic class assumes responsibility for too many disparate aspects of the system. It hoards data, coordinates numerous unrelated workflows, and directly manipulates downstream objects rather than delegating.

- **Detection Thresholds**:
  - Class Lines of Code (LOC) > 500 (or > 1000 in legacy codebases).
  - Method count > 15 public methods.
  - Excessive imports/dependencies (> 10 distinct packages/subsystems).
  - Low cohesion (methods operate on disjoint subsets of instance fields).
  - Frequent merge conflicts in version control.

### Root Causes
- Unchecked feature creep and incremental convenience edits ("just add one more method").
- Fear of creating new files or introducing cross-file boundaries.
- Failure to recognize distinct domain sub-responsibilities.

### Pattern Remedies & Architectural Solutions
1. **Single Responsibility Principle (SRP) Extraction**: Split into domain-focused services or entities.
2. **Facade Pattern**: Keep a simplified facade for external clients while delegating internally to specialized subsystem classes.
3. **Mediator Pattern**: If the God class coordinates many collaborating components, extract communication rules into a dedicated Mediator.
4. **Strategy / State Pattern**: Extract switch statements and variable algorithms into swappable strategy classes.

### Code Transformation Example

#### Before: God Class
```typescript
class OrderManager {
  // Persistence state
  private dbConnection: Database;
  // Notification state
  private emailClient: EmailService;
  // Payment state
  private stripeGateway: StripeClient;

  public processOrder(orderId: string): void {
    // 1. Direct SQL loading
    const order = this.dbConnection.query("SELECT * FROM orders WHERE id = ?", [orderId]);
    // 2. Tax calculation logic
    let tax = 0;
    if (order.country === "US") tax = order.subtotal * 0.08;
    else if (order.country === "FR") tax = order.subtotal * 0.20;
    // 3. Payment charging
    this.stripeGateway.charge(order.customerId, order.subtotal + tax);
    // 4. Direct inventory mutation
    this.dbConnection.execute("UPDATE inventory SET count = count - 1 WHERE item_id = ?", [order.itemId]);
    // 5. Email formatting and sending
    this.emailClient.send(order.customerEmail, `Your order ${orderId} is confirmed!`);
  }
}
```

#### After: Facade & Extracted Domain Collaborators
```typescript
// Dedicated Collaborators
class TaxCalculator {
  public calculate(country: string, subtotal: number): number {
    const rates: Record<string, number> = { US: 0.08, FR: 0.20 };
    return subtotal * (rates[country] ?? 0.10);
  }
}

// Facade coordinating focused components via Ports/Interfaces
class OrderFulfillmentFacade {
  constructor(
    private readonly orderRepo: OrderRepository,
    private readonly taxCalc: TaxCalculator,
    private readonly paymentService: PaymentGateway,
    private readonly notifier: NotificationPort
  ) {}

  public async processOrder(orderId: string): Promise<void> {
    const order = await this.orderRepo.findById(orderId);
    const tax = this.taxCalc.calculate(order.country, order.subtotal);
    await this.paymentService.charge(order.customerId, order.subtotal + tax);
    await this.orderRepo.decrementInventory(order.itemId, 1);
    await this.notifier.sendOrderConfirmation(order.customerEmail, orderId);
  }
}
```

---

## 2. Long Method / Cyclomatic Complexity

### Definition & Symptoms
A method contains too many lines, mixes high-level business rules with low-level plumbing, and has deeply nested branching logic (`if`, `else`, `switch`, `while`).

- **Detection Thresholds**:
  - Method LOC > 40 lines.
  - Cyclomatic Complexity (CC) > 10.
  - Nesting depth > 3 levels.
  - Parameter count > 4 arguments.

### Root Causes
- Procedural "scripting" inside object-oriented or functional architectures.
- Inline validation, error handling, and serialization placed directly inside core business algorithms.
- Progressive accumulation of special edge cases over time.

### Pattern Remedies & Architectural Solutions
1. **Strategy Pattern / Replace Conditional with Polymorphism**: Replace branching on type/status with polymorphic strategy objects.
2. **Template Method Pattern**: When the algorithm outline is fixed but individual steps vary across subtypes.
3. **Chain of Responsibility / Pipeline**: When inputs must pass through sequential validation, transformation, or filtering steps.
4. **Command Pattern**: Encapsulate complex operations into self-contained command objects with execution and undo semantics.

### Code Transformation Example

#### Before: High Cyclomatic Complexity
```python
def calculate_discount(customer_type: str, cart_total: float, loyalty_years: int) -> float:
    discount = 0.0
    if customer_type == "VIP":
        if cart_total > 500:
            discount = 0.25
        elif cart_total > 100:
            discount = 0.15
        else:
            discount = 0.05
    elif customer_type == "AFFILIATE":
        if loyalty_years > 2:
            discount = 0.12
        else:
            discount = 0.08
    elif customer_type == "REGULAR":
        if cart_total > 200 and loyalty_years > 3:
            discount = 0.05
    return cart_total * discount
```

#### After: Strategy Pattern
```python
from typing import Protocol

class DiscountStrategy(Protocol):
    def compute(self, cart_total: float, loyalty_years: int) -> float: ...

class VipDiscountStrategy:
    def compute(self, cart_total: float, loyalty_years: int) -> float:
        if cart_total > 500:
            return 0.25
        return 0.15 if cart_total > 100 else 0.05

class AffiliateDiscountStrategy:
    def compute(self, cart_total: float, loyalty_years: int) -> float:
        return 0.12 if loyalty_years > 2 else 0.08

class RegularDiscountStrategy:
    def compute(self, cart_total: float, loyalty_years: int) -> float:
        return 0.05 if cart_total > 200 and loyalty_years > 3 else 0.0

DISCOUNT_REGISTRY: dict[str, DiscountStrategy] = {
    "VIP": VipDiscountStrategy(),
    "AFFILIATE": AffiliateDiscountStrategy(),
    "REGULAR": RegularDiscountStrategy(),
}

def calculate_discount(customer_type: str, cart_total: float, loyalty_years: int) -> float:
    strategy = DISCOUNT_REGISTRY.get(customer_type, RegularDiscountStrategy())
    return cart_total * strategy.compute(cart_total, loyalty_years)
```

---

## 3. Primitive Obsession

### Definition & Symptoms
Relying exclusively on primitive types (`string`, `number`, `float`, `dict`, `map[string]any`) to represent domain concepts that possess invariants, formats, or behavioral rules.

- **Detection Thresholds**:
  - Repeated regex or validation logic for emails, phone numbers, postal codes, currencies scattered across multiple files.
  - Tuple or dictionary arguments passing pairs/triplets of correlated values (e.g., `(amount: float, currency: str)`, `(latitude: float, longitude: float)`).
  - String constants or integers used to model state machines without enum/type enforcement.

### Root Causes
- Perceived friction in declaring small domain types.
- Relational database schema mapping shortcuts where tables map directly to primitive entity fields.
- Convenience of standard library primitive serializations.

### Pattern Remedies & Architectural Solutions
1. **Value Object (DDD)**: Introduce immutable value objects that encapsulate self-validation and equality semantics.
2. **Type-Safe Enum / Sum Types**: Replace integer or string status codes with algebraic data types or enums.
3. **Builder Pattern / Parameter Object**: Group clusters of primitive arguments into cohesive configuration records.

### Code Transformation Example

#### Before: Primitives scattered with repetitive validation
```go
func TransferFunds(sourceAccountID string, targetAccountID string, amount float64, currency string) error {
    if amount <= 0 {
        return errors.New("amount must be positive")
    }
    if currency != "USD" && currency != "EUR" && currency != "GBP" {
        return errors.New("unsupported currency")
    }
    // business logic...
    return nil
}
```

#### After: Immutable Domain Value Objects
```go
type Currency string

const (
    USD Currency = "USD"
    EUR Currency = "EUR"
    GBP Currency = "GBP"
)

type Money struct {
    amount   int64 // Minor units (cents) to avoid floating point inaccuracies
    currency Currency
}

func NewMoney(cents int64, curr Currency) (Money, error) {
    if cents <= 0 {
        return Money{}, errors.New("amount must be positive")
    }
    switch curr {
    case USD, EUR, GBP:
        return Money{amount: cents, currency: curr}, nil
    default:
        return Money{}, fmt.Errorf("unsupported currency: %s", curr)
    }
}

func TransferFunds(source AccountID, target AccountID, funds Money) error {
    // Guarantees money is non-negative and currency is verified by construction
    return nil
}
```

---

## 4. Feature Envy

### Definition & Symptoms
A method in class `A` spends more time accessing data, calling getters, or manipulating fields of class `B` than operating on its own internal state.

- **Detection Thresholds**:
  - A method calls > 3 getters or fields on a foreign object parameter.
  - The method could be moved to the foreign class without taking any fields from its current class.
  - Violation of the Law of Demeter (`a.getB().getC().getValue()`).

### Root Causes
- Anemic domain models (data containers without behavior) paired with bloated procedural service classes.
- Poor localization of responsibilities during early development.

### Pattern Remedies & Architectural Solutions
1. **Move Method Refactoring**: Relocate the method directly onto the class holding the data.
2. **Visitor Pattern**: When operations must be performed on diverse data structures without polluting the data classes (e.g., AST traversal).
3. **Strategy Pattern**: Pass the host object as context to a strategy rather than extracting data into the caller.

### Code Transformation Example

#### Before: OrderService envies Customer state
```java
public class OrderService {
    public double calculateShippingDiscount(Customer customer) {
        // Envy: pulling multiple pieces of customer data to decide
        if (customer.getTier().equals("GOLD") && customer.getCompletedOrdersCount() > 50) {
            return customer.getBaseShippingRate() * 0.50;
        }
        return customer.getBaseShippingRate();
    }
}
```

#### After: Behavior placed with data (Information Expert)
```java
public class Customer {
    private String tier;
    private int completedOrdersCount;
    private double baseShippingRate;

    public double getDiscountedShippingRate() {
        if ("GOLD".equals(this.tier) && this.completedOrdersCount > 50) {
            return this.baseShippingRate * 0.50;
        }
        return this.baseShippingRate;
    }
}
```

---

## 5. Shotgun Surgery

### Definition & Symptoms
Making a single conceptual modification or adding one new business rule forces small, tedious edits across many different classes or files throughout the codebase.

- **Detection Thresholds**:
  - Pull requests for single issues touch 5+ distinct files with 1–2 line edits in each.
  - High risk of missing an update in an obscure module, leading to runtime inconsistency.
  - Duplication of decision logic across presentation, business, and persistence layers.

### Root Causes
- Logic that belongs together has been split across multiple layers or components without a single source of truth.
- Tight coupling between callers and concrete implementations.

### Pattern Remedies & Architectural Solutions
1. **Observer Pattern**: Use an event dispatcher to broadcast events so new features attach as independent listeners rather than modifying existing classes.
2. **Facade / Mediator**: Consolidate disparate touchpoints into a unified entry point.
3. **Factory Method / Registry**: Centralize polymorphic creation so adding a new type requires updating only one registration map.

### Code Transformation Example

#### Before: Adding an order status requires updating 6 disparate classes
Every class (`NotificationManager`, `BillingEngine`, `AnalyticsReporter`, `InventoryWorker`) contains its own `switch (order.status)` statement.

#### After: Event-Driven Observer Pattern
```typescript
interface OrderEvent {
  orderId: string;
  previousStatus: OrderStatus;
  newStatus: OrderStatus;
  timestamp: Date;
}

type OrderEventListener = (event: OrderEvent) => Promise<void>;

class OrderEventDispatcher {
  private listeners: OrderEventListener[] = [];

  public subscribe(listener: OrderEventListener): void {
    this.listeners.push(listener);
  }

  public async publish(event: OrderEvent): Promise<void> {
    await Promise.all(this.listeners.map((listener) => listener(event)));
  }
}

// Adding a new reaction simply registers a new listener; zero existing code is modified!
```

---

## 6. Divergent Change

### Definition & Symptoms
A single class is repeatedly modified in response to completely different types of changes. For example, modifying a class when the database engine changes, when payment provider APIs change, or when reporting formats change.

- **Detection Thresholds**:
  - Git history shows the class being edited in completely unrelated feature branches and bug fixes.
  - The class violates the Single Responsibility Principle: it has multiple actors or stakeholders demanding changes.

### Root Causes
- Conflating business logic with infrastructure, transport, or serialization concerns.
- Absence of layered or hexagonal boundaries.

### Pattern Remedies & Architectural Solutions
1. **Hexagonal Architecture (Ports & Adapters)**: Separate pure domain entities from driving/driven adapters.
2. **Bridge Pattern**: Decouple an abstraction from its implementation so both can vary independently.
3. **Decorator Pattern**: Attach secondary concerns (logging, metrics, caching) dynamically without modifying the core class.

### Code Transformation Example

#### Before: Mixed Concerns causing Divergent Change
```rust
struct UserAccount {
    id: String,
    username: String,
    balance: f64,
}

impl UserAccount {
    // Domain rule
    fn debit(&mut self, amount: f64) -> Result<(), &'static str> {
        if self.balance < amount { return Err("Insufficient funds"); }
        self.balance -= amount;
        Ok(())
    }

    // Divergent concern: Database persistence
    fn save_to_postgres(&self, conn: &PostgresConnection) {
        conn.execute("UPDATE users SET balance = $1 WHERE id = $2", &[&self.balance, &self.id]);
    }

    // Divergent concern: HTTP JSON response
    fn to_json(&self) -> String {
        format!("{{\"id\":\"{}\", \"balance\":{}}}", self.id, self.balance)
    }
}
```

#### After: Separated Domain & Ports/Adapters
```rust
// Pure domain model: only changes when account business rules change
pub struct UserAccount {
    id: String,
    username: String,
    balance: f64,
}

impl UserAccount {
    pub fn debit(&mut self, amount: f64) -> Result<(), &'static str> {
        if self.balance < amount { return Err("Insufficient funds"); }
        self.balance -= amount;
        Ok(())
    }
}

// Driven Port (Interface)
pub trait UserRepository {
    fn save(&self, account: &UserAccount) -> Result<(), RepositoryError>;
}
```

---

## 7. Inappropriate Intimacy

### Definition & Symptoms
Two classes spend too much time probing each other's private fields, internals, or implementation quirks. One class frequently inherits or accesses non-public members of another or bypasses interfaces.

- **Detection Thresholds**:
  - Subclasses overriding internal private/protected methods to fix or alter parent behavior.
  - Direct access to internal data structures rather than using designated public APIs.
  - Circular dependency graphs between two or more modules.

### Root Causes
- Failure to encapsulate class state.
- Misuse of inheritance instead of composition.

### Pattern Remedies & Architectural Solutions
1. **Mediator Pattern**: Decouple intimate components through a central coordinator.
2. **Adapter Pattern**: Introduce an adapter to mediate interface incompatibility cleanly.
3. **Replace Inheritance with Composition**: Favor dependency injection over subclassing.

### Code Transformation Example

#### Before: Inappropriate Intimacy (Bidirectional Internal State Probing)
```typescript
class Inventory {
  public _stockMap: Map<string, number> = new Map();
  public checkout!: CheckoutService;

  public restock(sku: string, qty: number): void {
    const current = this._stockMap.get(sku) ?? 0;
    this._stockMap.set(sku, current + qty);
    // Directly reaches into CheckoutService's private pending queue
    this.checkout._pendingSkus.delete(sku);
  }
}

class CheckoutService {
  public _pendingSkus: Set<string> = new Set();
  constructor(private readonly inventory: Inventory) {}

  public reserve(sku: string): boolean {
    // Bypasses Inventory API and mutates its internal map directly
    const stock = this.inventory._stockMap.get(sku) ?? 0;
    if (stock <= 0) {
      this._pendingSkus.add(sku);
      return false;
    }
    this.inventory._stockMap.set(sku, stock - 1);
    return true;
  }
}
```

#### After: Encapsulated APIs Coordinated via Mediator
```typescript
class Inventory {
  private readonly stockMap = new Map<string, number>();

  public tryDecrement(sku: string): boolean {
    const stock = this.stockMap.get(sku) ?? 0;
    if (stock <= 0) return false;
    this.stockMap.set(sku, stock - 1);
    return true;
  }

  public addStock(sku: string, qty: number): void {
    this.stockMap.set(sku, (this.stockMap.get(sku) ?? 0) + qty);
  }
}

class FulfillmentMediator {
  private readonly pendingSkus = new Set<string>();

  constructor(private readonly inventory: Inventory) {}

  public reserve(sku: string): boolean {
    if (this.inventory.tryDecrement(sku)) {
      return true;
    }
    this.pendingSkus.add(sku);
    return false;
  }

  public restock(sku: string, qty: number): void {
    this.inventory.addStock(sku, qty);
    this.pendingSkus.delete(sku);
  }
}
```

---

## 8. Leaky Persistence Abstraction

### Definition & Symptoms
Database-specific types, SQL statements, ORM transaction tokens, or query builders bleed out of data access modules into domain entities, service layers, and presentation controllers.

- **Detection Thresholds**:
  - Domain models annotated with `@Entity`, `@Table`, `@Column` with JPA or GORM annotations driving business decisions.
  - Service methods accepting raw database handles, SQL strings, or session objects as parameters.
  - Unit tests requiring an active database connection because business methods issue queries internally.

### Root Causes
- Misunderstanding Active Record vs Data Mapper patterns.
- Fast prototyping using framework ORM generators without establishing an application boundary.

### Pattern Remedies & Architectural Solutions
1. **Repository Pattern**: Provide in-memory collection-like semantics for domain object retrieval.
2. **Data Mapper Pattern**: Map database rows to pure domain entities and back, decoupling schema from domain logic.
3. **Ports & Adapters (Hexagonal)**: Place repository interfaces inside the domain ring and implementations inside the infrastructure ring.

### Code Transformation Example

#### Before: SQL & DB Handle Leaked into Domain Service
```python
import sqlite3

class InvoiceService:
    def mark_paid(self, conn: sqlite3.Connection, invoice_id: str) -> None:
        cursor = conn.execute("SELECT status, total_cents FROM invoices WHERE id = ?", (invoice_id,))
        row = cursor.fetchone()
        if row is None or row[0] == "PAID":
            raise ValueError("Invoice cannot be paid")
        conn.execute("UPDATE invoices SET status = 'PAID' WHERE id = ?", (invoice_id,))
        conn.commit()
```

#### After: Pure Domain Entity & Driven Repository Port
```python
from dataclasses import dataclass
from typing import Protocol

@dataclass
class Invoice:
    id: str
    status: str
    total_cents: int

    def mark_paid(self) -> None:
        if self.status == "PAID":
            raise ValueError("Invoice is already paid")
        self.status = "PAID"

class InvoiceRepository(Protocol):
    def get(self, invoice_id: str) -> Invoice | None: ...
    def save(self, invoice: Invoice) -> None: ...

class InvoiceService:
    def __init__(self, repo: InvoiceRepository) -> None:
        self._repo = repo

    def mark_paid(self, invoice_id: str) -> None:
        invoice = self._repo.get(invoice_id)
        if invoice is None:
            raise ValueError("Invoice not found")
        invoice.mark_paid()
        self._repo.save(invoice)
```

---

## 9. Speculative Generality

### Definition & Symptoms
Abstractions, interfaces, inheritance hierarchies, and extensibility hooks created "just in case" for future requirements that do not currently exist.

- **Detection Thresholds**:
  - Interfaces with exactly 1 concrete implementation throughout the entire repository.
  - Abstract classes with no concrete differentiation.
  - Unused generic type parameters, hooks, and configuration switches.
  - High indirection without tangible benefit (navigating through 4 interfaces to find a 2-line implementation).

### Root Causes
- Over-enthusiastic pattern application ("Patternitis").
- Premature optimization and speculative forecasting.
- Ignoring YAGNI ("You Aren't Gonna Need It") principles.

### Pattern Remedies & Architectural Solutions
1. **Collapse Hierarchy**: Merge abstract class into the single concrete class.
2. **Inline Class / Interface**: Eliminate unnecessary wrapper classes and interfaces.
3. **YAGNI Pruning**: Strictly delete speculative code paths and simplify to straightforward functions.

### Code Transformation Example

#### Before: Over-Engineered Single-Implementation Abstraction
```java
public interface StringNormalizerStrategy<TContext> {
    String normalize(String input, TContext context);
}

public abstract class AbstractStringNormalizer<TContext> implements StringNormalizerStrategy<TContext> {
    protected String preHook(String input) { return input; }
    protected String postHook(String input) { return input; }
}

public class DefaultTrimLowerNormalizer extends AbstractStringNormalizer<Void> {
    @Override
    public String normalize(String input, Void unused) {
        return postHook(preHook(input).trim().toLowerCase());
    }
}
```

#### After: YAGNI-Pruned Direct Function
```java
public final class StringNormalizer {
    private StringNormalizer() {}

    public static String normalize(String input) {
        return input.trim().toLowerCase();
    }
}
```

---

## SOLID Principle Cross-Reference & Repository Links

| Smell | Primary SOLID Violation(s) | Repository Reference |
| :--- | :--- | :--- |
| God Class / Divergent Change | **SRP** | `docs/docs/principles/solid.md` |
| Long Method / Conditional Ladder | **OCP** | `docs/docs/principles/solid.md` |
| Fragile Subclassing / Inappropriate Intimacy | **LSP**, **ISP** | `docs/docs/principles/solid.md`, `docs/docs/principles/law-of-demeter.md` |
| Leaky Persistence Abstraction | **DIP**, **SRP** | `docs/docs/architectures/hexagonal-ports-adapters.md` |
| Speculative Generality | YAGNI (Over-Abstraction) | `docs/docs/principles/code-reduction-yagni.md` |
| Full Smell-to-Pattern Matrix | All | `docs/docs/advisor-skill/smell-to-pattern-matrix.md` |
