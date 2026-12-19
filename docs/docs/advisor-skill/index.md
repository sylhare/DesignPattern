---
id: index
title: AI Design Pattern Advisor
sidebar_label: Overview
slug: /advisor-skill
---

# AI Design Pattern Advisor

The **AI Design Pattern Advisor** is an engineering skill for OpenCode, Claude Code, and modern AI coding assistants. It diagnoses structural code smells, evaluates architectural boundaries, routes design dilemmas through deterministic decision trees, and produces step-by-step refactoring recipes.

Rather than blindly recommending design patterns, the advisor balances maintainability against cognitive load, indirection cost, and **YAGNI (You Aren't Gonna Need It)** principles. The skill definition and reference catalogs live in [`skills/design-pattern-advisor/`](https://github.com/sylhare/DesignPattern/tree/master/skills/design-pattern-advisor) on GitHub ([`SKILL.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/SKILL.md)).

---

## Capabilities & Architecture

```mermaid
graph LR
    Input[Code / Diff / Problem Spec] --> SmellEngine[Smell & Metric Engine]
    SmellEngine --> DecisionTree[Deterministic Decision Tree]
    DecisionTree --> PatternSelector[Pattern & Architecture Matching]
    PatternSelector --> RecipeGenerator[Refactoring Recipe Generator]
    RecipeGenerator --> TradeOff[Trade-Off & YAGNI Guard]
    TradeOff --> Report[Standard Advisory Report]
```

### Key Highlights:
1. **Multi-Paradigm Smell Detection**: Analyzes quantitative thresholds (LOC, cyclomatic complexity, parameter count, coupling) for 9 classic code smells including God Classes, Primitive Obsession, Leaky Persistence, and Shotgun Surgery.
2. **Deterministic Decision Trees**: Guides architectural decisions from problem space to concrete GoF, Concurrency, and Architectural layouts.
3. **Mechanical Refactoring Recipes**: Generates phased refactoring plans with characterization tests, invariant locks, and before/after code transformations.
4. **Polyglot Idiom Awareness**: Formulates recommendations tailored to language-specific idioms (TypeScript, React, Go, Python, Java, Kotlin, and Rust).

---

## Invoking the Skill

### In OpenCode / Claude Code
The advisor skill can be invoked directly from your terminal or chat session:

```bash
# Analyze a specific smelly class or file
/skill design-pattern-advisor Analyze src/services/OrderManager.ts for God Class smells

# Evaluate architectural drift on the current branch diff
/skill design-pattern-advisor Review current branch diff against Hexagonal architecture principles

# Seek design advice for a new subsystem requirement
/skill design-pattern-advisor What design pattern should I use for a multi-stage data processing pipeline with backpressure in Go?
```

### Natural Language Queries
You can also invoke the advisor conversationally:
- *"This payment processing function has a 40-line switch statement. What pattern should I refactor it to, and what are the exact steps?"*
- *"We are building an order fulfillment engine in Kotlin. Should we use DDD or Hexagonal Architecture?"*
- *"Does this class suffer from Feature Envy or Inappropriate Intimacy? Show me a before/after diff."*

---

## Interactive Decision Trees

### 1. GoF & Concurrency Pattern Decision Tree

Use this interactive flowchart to route from a specific design challenge to the most fitting Gang of Four or Concurrency pattern:

```mermaid
flowchart TD
    Start([What is your core design challenge?]) --> Cat{Categorize Challenge}

    %% Main Branches
    Cat -->|Object Creation & Setup| Creational[Creational Patterns]
    Cat -->|Class/Object Assembly & Interfaces| Structural[Structural Patterns]
    Cat -->|Algorithms, Communication & State| Behavioral[Behavioral Patterns]
    Cat -->|Thread Safety, Tasks & Streams| Concurrency[Concurrency Patterns]

    %% Creational Branch
    Creational --> C1{Creation Challenge}
    C1 -->|Multi-step setup or >4 constructor params| Builder["<b>Builder Pattern</b><br/>Fluent step-by-step assembly; enforces invariants"]
    C1 -->|Decouple client from concrete classes| C2{Single product or family?}
    C2 -->|Single product type / subclass decides| FactoryMethod["<b>Factory Method</b><br/>Subclasses or registries instantiate concrete product"]
    C2 -->|Family of related / dependent products| AbstractFactory["<b>Abstract Factory</b><br/>Creates families of compatible objects without concrete names"]
    C1 -->|Expensive initialization / clone runtime state| Prototype["<b>Prototype Pattern</b><br/>Clone pre-configured existing instance"]
    C1 -->|Single global instance required| C3{Strict requirement?}
    C3 -->|Modern clean architecture| DI["<b>Dependency Injection (DI)</b><br/>Scoped or singleton lifecycle managed by container"]
    C3 -->|Legacy / standalone utility| Singleton["<b>Singleton (Thread-Safe)</b><br/>Private constructor with OnceLock / Double-Checked lock"]

    %% Structural Branch
    Structural --> S1{Structural Challenge}
    S1 -->|Incompatible interface needs to work with client| Adapter["<b>Adapter Pattern</b><br/>Wraps incompatible adaptee in expected interface"]
    S1 -->|Add responsibilities dynamically without subclassing| Decorator["<b>Decorator Pattern</b><br/>Wraps component with identical interface; stacks behaviors"]
    S1 -->|Simplify complex subsystem behind clean API| Facade["<b>Facade Pattern</b><br/>High-level entry point delegating to internal subsystem"]
    S1 -->|Tree hierarchy; treat leaf and container uniformly| Composite["<b>Composite Pattern</b><br/>Recursive tree traversal with uniform component interface"]
    S1 -->|Decouple abstraction from implementation| Bridge["<b>Bridge Pattern</b><br/>Separates orthogonal axes of variation via composition"]
    S1 -->|Millions of tiny objects causing memory bloat| Flyweight["<b>Flyweight Pattern</b><br/>Share intrinsic immutable state; pass extrinsic context"]
    S1 -->|Access control, lazy initialization, caching or remote| Proxy["<b>Proxy Pattern</b><br/>Surrogate object controlling access to real subject"]

    %% Behavioral Branch
    Behavioral --> B1{Behavioral Challenge}
    B1 -->|Multiple algorithm variants / switch statement| Strategy["<b>Strategy Pattern</b><br/>Encapsulates interchangeable algorithms in swappable classes"]
    B1 -->|Object behavior changes as internal state alters| State["<b>State Pattern</b><br/>Encapsulate state-specific behavior in state objects"]
    B1 -->|Queue, log, schedule or undo/redo actions| Command["<b>Command Pattern</b><br/>Encapsulate request as object with execute and undo methods"]
    B1 -->|1-to-many change notification; decouple publisher| Observer["<b>Observer / Pub-Sub</b><br/>Subject broadcasts state changes to registered listeners"]
    B1 -->|Sequence of potential handlers / validation pipeline| CoR["<b>Chain of Responsibility</b><br/>Pass request along chain until a handler processes it"]
    B1 -->|Chaotic many-to-many peer communication| Mediator["<b>Mediator Pattern</b><br/>Central coordinator handles communication between colleagues"]
    B1 -->|Invariant workflow skeleton with customizable steps| TemplateMethod["<b>Template Method</b><br/>Base class defines algorithm skeleton; subclasses hook steps"]
    B1 -->|New operations on heterogeneous class structures| Visitor["<b>Visitor Pattern</b><br/>Double dispatch routes operations without modifying classes"]
    B1 -->|Traverse collection without exposing representation| Iterator["<b>Iterator Pattern</b><br/>Sequential access abstraction (or language built-in generators)"]
    B1 -->|Capture & restore state without breaking encapsulation| Memento["<b>Memento Pattern</b><br/>Originator saves and restores state snapshots via Caretaker"]

    %% Concurrency Branch
    Concurrency --> CC1{Concurrency Challenge}
    CC1 -->|Limit concurrent execution of flood of tasks| WorkerPool["<b>Worker Pool</b><br/>Fixed pool of worker threads/goroutines consuming from queue"]
    CC1 -->|Frequent concurrent reads, rare atomic writes| RWLock["<b>Read-Write Lock</b><br/>Shared read access, exclusive write lock"]
    CC1 -->|Staged streaming data transformation pipeline| Pipeline["<b>Pipeline / Channel Pattern</b><br/>Asynchronous stages connected by buffered channels"]
    CC1 -->|Autonomous state machine processing async messages| Actor["<b>Active Object / Actor</b><br/>Private queue and single execution thread eliminate locks"]
    CC1 -->|Thread-safe one-time initialization| OnceInit["<b>Once / Double-Checked Lock</b><br/>Thread-safe lazy initialization with minimal lock overhead"]
```

---

### 2. Architectural Layout Decision Tree

Use this flowchart to determine whether to structure your system as Hexagonal (Ports & Adapters), MVC, Domain-Driven Design (DDD), Clean Architecture, or a Minimal Layered layout:

```mermaid
flowchart TD
    Start([System Architecture Decision: Where to begin?]) --> Q1{What is the primary nature of the application?}

    %% Branch 1: Simple CRUD
    Q1 -->|Simple CRUD, reporting or script| CRUD{Does it have complex business rules?}
    CRUD -->|No: Straightforward data pass-through| Layered["<b>Minimal Layered / Transaction Script</b><br/>Controller -> Service -> Repository / ORM<br/><i>Warning: Do not over-architect with DDD or Hexagonal!</i>"]
    CRUD -->|Yes: Growing business logic| Transition["<b>Transition toward Hexagonal Ports & Adapters</b><br/>Isolate growing domain logic before coupling deeper"]

    %% Branch 2: Web UI / SSR
    Q1 -->|Server-rendered UI / Traditional Web App| MVC_Branch{Is UI logic tied directly to server routes?}
    MVC_Branch -->|Yes: Server templates, form posts| MVC["<b>Model-View-Controller (MVC)</b><br/>Model: Domain/Data<br/>View: Rendered Templates<br/>Controller: HTTP routing and input handling"]
    MVC_Branch -->|No: Decoupled Single-Page App / Mobile Backend| API_Backend[REST / GraphQL API Backend]
    API_Backend --> Q2{Evaluate Domain Complexity}

    %% Branch 3: API & Enterprise Backend
    Q1 -->|Enterprise Service, Microservice, or API Core| Q2

    %% Domain Complexity Branch
    Q2 -->|Low to Moderate: Standard services and workflows| Hex_Check{Is testability and swappable persistence critical?}
    Hex_Check -->|Yes: Need 100% in-memory testing without DB/network| Hexagonal["<b>Hexagonal Architecture (Ports & Adapters)</b><br/>• Core Domain in center (pure logic)<br/>• Driving Ports: Inbound Use Cases<br/>• Driven Ports: Outbound Repositories/Gateways<br/>• Adapters: DB, HTTP, Messaging"]
    Hex_Check -->|No: Standard framework conventions suffice| StandardLayered["<b>Three-Tier Layered Architecture</b><br/>API -> Service Layer -> Persistence Layer"]

    Q2 -->|High: Rich business invariants, domain events, ubiquitous language| DDD_Check{Team scale & bounded contexts?}
    DDD_Check -->|Single team, monolithic domain core| DDDTactical["<b>Tactical Domain-Driven Design (DDD)</b><br/>• Entities (Identity)<br/>• Value Objects (Immutability)<br/>• Aggregates (Consistency boundary)<br/>• Domain Repositories & Domain Events"]
    DDD_Check -->|Multiple teams, distinct subdomains, enterprise scale| DDDStrategic["<b>Strategic + Tactical DDD</b><br/>• Bounded Contexts & Context Mapping<br/>• Anti-Corruption Layers (ACL)<br/>• Microservices or Modular Monolith"]

    %% Clean Architecture comparison
    Hexagonal -.->|Strict enterprise multi-ring onion model| CleanArch["<b>Clean Architecture (Onion Rings)</b><br/>Concentric circles: Entities -> Use Cases -> Interface Adapters -> Frameworks.<br/>Strict inward Dependency Inversion Rule."]
    DDDTactical -.->|Frequently composed with| Hexagonal
```

---

## Anatomy of an Advisory Report

Every evaluation generates a structured report with actionable sections:

```markdown
# AI Design Advisor Report: [Component Name]

## 1. Executive Summary & Diagnostic Score
- Primary Smell: God Class / Primitive Obsession
- Severity: High
- Recommended Remedy: Facade Pattern + Value Objects

## 2. Smell Analysis & Evidence
- Lines of Code: 742 LOC (Threshold: > 500)
- Public Methods: 28 (Threshold: > 15)
- Coupling: Directly queries PostgreSQL driver and sends SendGrid emails from business methods.

## 3. Recommended Pattern & Decision Path
- Decision Path: Structural -> Subsystem coordination -> Facade
- Language Idiom: TypeScript class delegating to strongly typed domain interfaces.

## 4. Refactoring Recipe
1. Write characterization integration test locking current inputs/outputs.
2. Extract TaxCalculator and NotificationService collaborators.
3. Introduce OrderFulfillmentFacade providing clean API to controllers.
4. Replace raw SQL with typed Repository port.

## 5. Trade-offs & "When NOT to Use"
- Gained: Single Responsibility, unit testability without DB, independent scaling.
- Cost: 3 new files, minor delegation overhead.
- Guardrail: Do not extract if the workflow has only 1 step or never changes.
```

---

## Related Guides & Skill Sources

- **[Code Smell to Pattern Matrix](/docs/advisor-skill/smell-matrix)**: Quick reference lookup table mapping symptoms and smells directly to design pattern remedies.
- **[GoF Design Patterns Catalog](/docs/category/gof-design-patterns)**: Reference implementations across languages.
- **[Architectural Layouts](/docs/category/architectural-layouts)**: Deep dives into Hexagonal, MVC, and Domain-Driven Design.
- **GitHub Skill Directory**: [`skills/design-pattern-advisor/`](https://github.com/sylhare/DesignPattern/tree/master/skills/design-pattern-advisor)
  - [`SKILL.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/SKILL.md)
  - [`decision-trees/pattern-decision-tree.mermaid`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/decision-trees/pattern-decision-tree.mermaid)
  - [`decision-trees/architectural-decision-tree.mermaid`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/decision-trees/architectural-decision-tree.mermaid)
  - [`references/smell-catalog.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/references/smell-catalog.md)
  - [`references/refactoring-recipes.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/references/refactoring-recipes.md)

---

## Further Reading & References

- Martin Fowler — *Refactoring: Improving the Design of Existing Code* (2nd ed., Addison-Wesley, 2018)
- Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides — *Design Patterns: Elements of Reusable Object-Oriented Software* (GoF, Addison-Wesley, 1994)
- [Refactoring.Guru — Design Patterns & Refactoring](https://refactoring.guru/)
- Robert C. Martin — *Clean Architecture: A Craftsman's Guide to Software Structure and Design* (Prentice Hall, 2017)
