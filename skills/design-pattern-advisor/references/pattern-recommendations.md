# Design Pattern & Architecture Recommendation Rules

This guide maps architectural and design problems to appropriate patterns across six categories: Creational, Structural, Behavioral, Concurrency, Architectural Layouts, and React UI Idioms. Each pattern includes its trigger conditions, mechanics, trade-offs, and critical **"When NOT to use"** guardrails.

### Repository Cross-References
- **Documentation**: `docs/docs/patterns/` (`creational/`, `structural/`, `behavioral/`, `concurrency/`), `docs/docs/architectures/`, `docs/docs/idiomatic/`, `docs/docs/principles/solid.md`, `docs/docs/synergies/order-fulfillment-engine.md`
- **Language Implementations**:
  - **Go**: `examples/go/pkg/patterns/`, `examples/go/pkg/architectures/`, `examples/go/pkg/synergies/`
  - **TypeScript / React**: `examples/typescript/src/patterns/`, `examples/typescript/src/architectures/`, `examples/typescript/src/synergies/`
  - **Python**: `examples/python/src/design_patterns/patterns/`, `examples/python/src/design_patterns/architectures/`, `examples/python/src/design_patterns/synergies/`
  - **Java**: `examples/java/src/main/java/com/designpattern/patterns/`, `examples/java/src/main/java/com/designpattern/architectures/`, `examples/java/src/main/java/com/designpattern/synergies/`
  - **Kotlin**: `examples/kotlin/src/main/kotlin/com/designpattern/patterns/`, `examples/kotlin/src/main/kotlin/com/designpattern/synergies/`
  - **Rust**: `examples/rust/src/patterns/`, `examples/rust/src/synergies/`

---

## 1. Creational Patterns

Creational patterns abstract the instantiation process, making systems independent of how objects are created, composed, and represented.

### 1.1 Factory Method
- **Problem Signature**: A class cannot anticipate the exact class of objects it must create, or wants subclasses to specify the object to be instantiated.
- **Core Mechanics**: Define an interface for creating an object, but let subclasses or registration factories decide which class to instantiate.
- **Trade-offs**:
  - *Pros*: Eliminates tight coupling between creator and concrete products; adheres to Single Responsibility and Open-Closed principles.
  - *Cons*: Might require subclassing the creator class solely to instantiate a specific product.
- **When NOT to Use**:
  - When the list of concrete products is static, small (1–2 classes), and never changes. Simple direct instantiation (`new MyClass()`) is clearer.

### 1.2 Abstract Factory
- **Problem Signature**: A system must be independent of how its products are created, and needs to work with multiple families of related or dependent products (e.g., cross-platform UI widgets: Mac vs Windows vs Linux).
- **Core Mechanics**: Provide an interface for creating families of related products without specifying their concrete classes.
- **Trade-offs**:
  - *Pros*: Ensures product compatibility within a family; isolates concrete classes; promotes consistency.
  - *Cons*: High upfront complexity; introducing a new product type requires modifying the abstract factory interface and all implementations.
- **When NOT to Use**:
  - When products do not belong to cohesive families or when products have radically different lifecycle needs.

### 1.3 Builder
- **Problem Signature**: Constructing complex objects requires telescoping constructors with >4 parameters, many optional fields, or multi-step assembly.
- **Core Mechanics**: Separate the construction of a complex object from its representation, using a fluent step-by-step builder.
- **Trade-offs**:
  - *Pros*: Clear fluent syntax; prevents telescoping constructors; enforces object invariants before building (`build()`).
  - *Cons*: Increases code size with boilerplate builder classes (mitigated in Kotlin with default arguments, in Python with kwargs/dataclasses).
- **When NOT to Use**:
  - When objects are simple (1–3 fields) or immutable records with clear constructor semantics.

### 1.4 Prototype
- **Problem Signature**: Object creation is costly (e.g., requires database/network lookup), or classes to instantiate are specified at runtime by cloning a prototype instance.
- **Core Mechanics**: Specify the kinds of objects to create using a prototypical instance, and create new objects by copying this prototype (shallow or deep copy).
- **Trade-offs**:
  - *Pros*: Bypasses expensive initialization constructors; enables dynamic runtime configuration.
  - *Cons*: Cloning complex object graphs with circular references is tricky and error-prone.
- **When NOT to Use**:
  - When objects have simple constructors or contain uncloneable resources (active file handles, open sockets, thread locks).

### 1.5 Singleton / Dependency Injection
- **Problem Signature**: A class must have exactly one globally accessible instance across the entire application lifecycle (e.g., connection pool, configuration registry).
- **Core Mechanics**: Private constructor, static instance handle with thread-safe lazy or eager initialization.
- **Trade-offs**:
  - *Pros*: Controlled single instance; lazy allocation.
  - *Cons*: Introduces hidden global state; complicates unit testing (impossible to mock without global mutation); causes concurrency contention.
- **When NOT to Use**:
  - **Almost always favor Dependency Injection (DI)** with singleton lifecycle scope over classic GoF Singleton. Never use to hide global variables.

---

## 2. Structural Patterns

Structural patterns deal with object and class composition to form larger, flexible structures.

### 2.1 Adapter
- **Problem Signature**: An existing class's interface is incompatible with the interface expected by clients.
- **Core Mechanics**: Wrap an existing class (adaptee) inside an adapter that implements the target interface, translating calls.
- **Trade-offs**:
  - *Pros*: Reuses legacy or third-party code without altering original source; decouples client from specific implementation.
  - *Cons*: Adds an extra layer of indirection and minor delegation latency.
- **When NOT to Use**:
  - When you have control over both client and service interfaces and can simply refactor them to match directly.

### 2.2 Bridge
- **Problem Signature**: An abstraction and its implementation should vary independently without a combinatorial explosion of subclasses (e.g., `Shape` [Circle, Square] x `Renderer` [DirectX, OpenGL]).
- **Core Mechanics**: Decouple an abstraction from its implementation by putting them in separate class hierarchies and connecting via composition.
- **Trade-offs**:
  - *Pros*: Avoids orthogonal class hierarchies (`CartesianProduct` of classes); hides implementation details from clients.
  - *Cons*: Increases architectural complexity and cognitive overhead.
- **When NOT to Use**:
  - When there is only one platform or implementation and no foreseeable need to swap it.

### 2.3 Composite
- **Problem Signature**: Clients need to treat individual objects and compositions of objects uniformly in a part-whole tree hierarchy (e.g., UI component trees, file system nodes).
- **Core Mechanics**: Define an interface common to both leaf nodes and containers; containers delegate operations recursively to children.
- **Trade-offs**:
  - *Pros*: Simplifies client code; easy to add new component types.
  - *Cons*: Can make design overly general; hard to restrict which children can be added to specific containers at compile time.
- **When NOT to Use**:
  - When data structures are flat or when leaves and containers share zero common behavior.

### 2.4 Decorator
- **Problem Signature**: Need to add responsibilities to individual objects dynamically and transparently without subclassing (e.g., adding logging, compression, caching, or rate limiting to a service stream).
- **Core Mechanics**: Enclose an object in another object that conforms to the same interface, adding behavior before or after delegating.
- **Trade-offs**:
  - *Pros*: More flexible than static inheritance; enables mix-and-match feature composition; adheres to Single Responsibility.
  - *Cons*: Proliferation of small wrapper objects; order of decorator wrapping can introduce subtle bugs; difficult to debug nested stack traces.
- **When NOT to Use**:
  - When behavior needs to be modified for an entire class hierarchy permanently rather than per-instance.

### 2.5 Facade
- **Problem Signature**: Clients need a simple, unified interface to a complex, tightly-coupled subsystem of multiple classes.
- **Core Mechanics**: Provide a higher-level interface that coordinates multiple lower-level subsystem components.
- **Trade-offs**:
  - *Pros*: Decouples clients from subsystem internal details; promotes subsystem modularity.
  - *Cons*: Risk of turning the Facade into a God object if it begins accumulating domain logic rather than delegating.
- **When NOT to Use**:
  - When the subsystem is already small (1–2 classes) or when clients genuinely require fine-grained access to individual subsystem methods.

### 2.6 Flyweight
- **Problem Signature**: A program must create thousands or millions of small objects that cause memory exhaustion due to duplicate state.
- **Core Mechanics**: Share intrinsic (immutable, common) state between multiple contexts, passing extrinsic (unique, contextual) state as method arguments.
- **Trade-offs**:
  - *Pros*: Drastic reduction in memory footprint for massive collections.
  - *Cons*: CPU-memory trade-off: computing extrinsic state can trade CPU cycles for memory; introduces complexity in state management.
- **When NOT to Use**:
  - When object count is in the hundreds or thousands where memory consumption is negligible.

### 2.7 Proxy
- **Problem Signature**: Need to control access to an object, provide lazy loading (virtual proxy), caching, security verification (protection proxy), or remote network communication (remote proxy).
- **Core Mechanics**: Provide a surrogate or placeholder for another object to control access to it, conforming to the same interface.
- **Trade-offs**:
  - *Pros*: Transparent to clients; allows lazy evaluation and access control without modifying original subject.
  - *Cons*: Adds latency to calls; increases number of classes.
- **When NOT to Use**:
  - When access control, caching, or lazy initialization can be cleanly solved at the framework or infrastructure level.

---

## 3. Behavioral Patterns

Behavioral patterns focus on algorithms, communication, and the assignment of responsibilities between objects.

### 3.1 Chain of Responsibility
- **Problem Signature**: More than one object may handle a request, and the handler isn't known a priori; or requests must pass through sequential validation/enrichment pipelines.
- **Core Mechanics**: Chain receiving objects and pass the request along the chain until an object handles it or the end is reached.
- **Trade-offs**:
  - *Pros*: Decouples sender and receivers; dynamic reconfiguration of processing pipeline.
  - *Cons*: Request can fall off the end unhandled; harder to trace execution flow through long chains.
- **When NOT to Use**:
  - When exact handler is known at compile time or when a simple `if-else` or switch statement suffices.

### 3.2 Command
- **Problem Signature**: Need to parameterize objects with operations, queue requests, schedule asynchronous execution, or support undo/redo and transactional rollback.
- **Core Mechanics**: Encapsulate all information needed to perform an action (receiver, method, arguments) inside a standalone command object.
- **Trade-offs**:
  - *Pros*: Decouples invoker from receiver; enables macro commands, undo stacks, and deferred job queues.
  - *Cons*: Introduces a class for every individual operation, increasing file proliferation.
- **When NOT to Use**:
  - For immediate, synchronous method calls that will never require queuing, logging, or undoing.

### 3.3 Iterator
- **Problem Signature**: Need to traverse an aggregate object's elements without exposing its internal representation (list, tree, graph, hash table).
- **Core Mechanics**: Provide a uniform interface (`hasNext()`, `next()`) for accessing elements sequentially.
- **Trade-offs**:
  - *Pros*: Supports multiple concurrent traversals over the same aggregate; isolates traversal algorithms.
  - *Cons*: Redundant in modern languages with first-class generator / iterator support (`yield`, `for..in`, `Iterator` traits).
- **When NOT to Use**:
  - Do not implement custom iterator classes when language built-ins (e.g., Python generators, Rust `IntoIterator`, JS `Symbol.iterator`) already provide idiomatic solutions.

### 3.4 Mediator
- **Problem Signature**: A set of peer objects communicate in complex, chaotic ways (spaghetti dependencies), making them tightly coupled and hard to understand or test in isolation.
- **Core Mechanics**: Encapsulate collective behavior in a mediator object; peers (colleagues) communicate only via the mediator rather than directly.
- **Trade-offs**:
  - *Pros*: Reduces many-to-many relationships to one-to-many; centralizes interaction logic.
  - *Cons*: Mediator can easily morph into an unmaintainable God Class.
- **When NOT to Use**:
  - When objects have simple one-to-one or one-to-two dependencies.

### 3.5 Memento
- **Problem Signature**: Need to capture and externalize an object's internal state so it can be restored later (undo/redo, rollback), without violating encapsulation.
- **Core Mechanics**: Originator creates a snapshot memento; caretaker stores memento without inspecting its internals; originator restores state from memento.
- **Trade-offs**:
  - *Pros*: Preserves encapsulation while enabling full state rollback.
  - *Cons*: High memory consumption if states are large or snapshots are taken frequently.
- **When NOT to Use**:
  - When object state is already immutable or when state reconstruction from an event log (Event Sourcing) is preferred.

### 3.6 Observer (Publish-Subscribe)
- **Problem Signature**: When changes to one object's state require changing others, and you don't know how many objects need to change or want to decouple them.
- **Core Mechanics**: Subject maintains a list of dependents (observers) and notifies them automatically of state changes by calling their update method.
- **Trade-offs**:
  - *Pros*: Open-Closed Principle: add new subscribers without modifying publisher; loose coupling.
  - *Cons*: Unpredictable update ordering; potential memory leaks ("lapsed listener" problem) if subscribers are not unregistered.
- **When NOT to Use**:
  - When dependencies are strictly linear and sequential, or in high-frequency tight loops where direct function calls are required.

### 3.7 State
- **Problem Signature**: An object's behavior depends on its state, and it must change its behavior at runtime as its state changes (e.g., Connection: Disconnected, Connecting, Connected).
- **Core Mechanics**: Encapsulate state-specific behavior in separate state classes; context delegates requests to current state object.
- **Trade-offs**:
  - *Pros*: Cleans up large switch/if statements; makes state transitions explicit.
  - *Cons*: Overkill for state machines with only 2–3 states and rare transitions.
- **When NOT to Use**:
  - When state transitions are trivial flags (`isActive: boolean`). Prefer pattern matching / discriminated unions in modern languages.

### 3.8 Strategy
- **Problem Signature**: A class has multiple variants of an algorithm, or algorithm variants should be selected or swapped at runtime.
- **Core Mechanics**: Define a family of algorithms, encapsulate each one, and make them interchangeable via an interface.
- **Trade-offs**:
  - *Pros*: Eliminates conditional statements; enables runtime swapping; isolates algorithm implementations.
  - *Cons*: Clients must be aware of differences between strategies to select the right one; increases class count.
- **When NOT to Use**:
  - When there are only 1–2 algorithms that rarely change. In modern functional languages, pass a closure or lambda instead of a class.

### 3.9 Template Method
- **Problem Signature**: Two or more classes share the exact same algorithm invariant skeleton, but differ in specific invariant steps.
- **Core Mechanics**: Define the skeleton of an algorithm in a base class method, deferring some steps to subclasses via hook methods.
- **Trade-offs**:
  - *Pros*: Promotes code reuse; enforces overarching workflow structure.
  - *Cons*: Rigid inheritance coupling; violates Liskov Substitution Principle if subclasses override skeleton steps inappropriately.
- **When NOT to Use**:
  - Favor **Strategy or functional composition** over inheritance when steps can be passed as function callbacks.

### 3.10 Visitor
- **Problem Signature**: Need to perform operations on elements of a complex heterogeneous object structure (e.g., compiler AST) without modifying the element classes.
- **Core Mechanics**: Use double dispatch (`element.accept(visitor)` -> `visitor.visitElement(this)`) to route operations dynamically.
- **Trade-offs**:
  - *Pros*: Easy to add new operations across an entire class hierarchy; groups related behavior in one visitor class.
  - *Cons*: Adding a new element class requires updating all visitor interfaces and implementations; breaks encapsulation if visitor needs private state.
- **When NOT to Use**:
  - When the element hierarchy changes frequently, or in languages with native algebraic data types and pattern matching (Rust, Kotlin, Scala).
- **Repo Docs**: `docs/docs/patterns/behavioral/visitor.md`

### 3.11 Interpreter
- **Problem Signature**: A recurring domain problem can be expressed as sentences in a small, well-defined language or grammar (e.g., boolean filter expressions, pricing rule DSLs, query predicates).
- **Core Mechanics**: Represent each grammar rule as a Terminal or Non-Terminal Expression node in an Abstract Syntax Tree (AST) with a uniform `interpret(context)` method.
- **Trade-offs**:
  - *Pros*: Easy to extend or compose grammar rules via AST nodes; clear mapping from BNF grammar to code.
  - *Cons*: Class explosion and performance degradation for complex grammars; hard to maintain once grammar exceeds ~15–20 rules.
- **When NOT to Use**:
  - For complex languages or high-throughput parsing—use a dedicated parser generator (ANTLR, Tree-sitter, Pest) or an embedded scripting engine instead.
- **Repo Docs**: `docs/docs/patterns/behavioral/interpreter.md`

---

## 4. Concurrency Patterns

Concurrency patterns coordinate simultaneous execution across threads, event loops, or asynchronous tasks.

### 4.1 Worker Pool
- **Problem Signature**: A flood of asynchronous tasks must be executed without overwhelming system resources (CPU, threads, memory, database connections).
- **Core Mechanics**: Fixed number of pre-allocated worker threads/goroutines consume tasks from a bounded queue.
- **Trade-offs**:
  - *Pros*: Prevents out-of-memory crashes; bounds concurrency; reuses thread resources.
  - *Cons*: Risk of head-of-line blocking if task execution times vary wildly; risk of deadlock if workers submit subtasks to the same pool.
- **When NOT to Use**:
  - When tasks are extremely lightweight and the runtime already uses cooperative M:N green threads (e.g., Go goroutines, Erlang actors).

### 4.2 Read-Write Lock
- **Problem Signature**: A shared data structure is frequently read by many concurrent readers, but infrequently modified by writers.
- **Core Mechanics**: Multiple concurrent readers can hold read locks simultaneously; writers acquire exclusive access.
- **Trade-offs**:
  - *Pros*: Vastly superior throughput compared to standard mutex for read-heavy workloads.
  - *Cons*: Potential writer starvation if readers continually arrive; higher lock acquisition overhead than simple mutex.
- **When NOT to Use**:
  - For write-heavy workloads (standard Mutex is faster) or when data can be kept immutable.

### 4.3 Pipeline / Channel
- **Problem Signature**: Data must pass through a sequence of processing, filtering, and transformation stages concurrently.
- **Core Mechanics**: Each stage runs in its own goroutine/thread, connected by buffered or unbuffered channels/queues.
- **Trade-offs**:
  - *Pros*: Natural stream processing; backpressure handling; isolation of stages.
  - *Cons*: Channel buffer sizing tuning required; complex error propagation and teardown semantics.
- **When NOT to Use**:
  - For simple batch operations where in-memory vector transformations (`map`/`filter`) are fast enough.

### 4.4 Active Object / Actor
- **Problem Signature**: Multiple threads need to invoke methods on an object without race conditions or explicit lock contention.
- **Core Mechanics**: Object maintains its own private message queue and thread; method invocations enqueue messages and return promises/futures.
- **Trade-offs**:
  - *Pros*: Eliminates low-level locks; avoids deadlocks; clean asynchronous mental model.
  - *Cons*: Message serialization overhead; debugging asynchronous message delivery order is challenging.
- **When NOT to Use**:
  - For synchronous, latency-critical operations requiring instant return values.
- **Repo Docs**: `docs/docs/patterns/concurrency/active-object.md`

### 4.5 Producer-Consumer
- **Problem Signature**: One or more producers generate work items at variable rates while one or more consumers process them independently, requiring decoupling and backpressure.
- **Core Mechanics**: Producers push items into a thread-safe bounded queue/channel; consumers pull items concurrently. Bounded capacity applies backpressure when consumers lag, preventing unbounded memory growth.
- **Trade-offs**:
  - *Pros*: Decouples production rate from consumption rate; absorbs traffic bursts; prevents OOM via bounded buffers.
  - *Cons*: Requires careful shutdown signaling (poison pill / channel close) to avoid goroutine/thread leaks or dropped items.
- **When NOT to Use**:
  - When work is strictly request-response with low latency requirements and no rate mismatch between caller and processor.
- **Repo Docs**: `docs/docs/patterns/concurrency/producer-consumer.md`

---

## 5. Architectural Layouts

System-level architectural patterns organize boundaries, dependencies, and responsibilities across applications.

### 5.1 Hexagonal Architecture (Ports & Adapters)
- **Problem Signature**: Application core logic is tightly coupled to databases, web frameworks, message queues, or third-party APIs, making unit testing impossible without live infrastructure.
- **Core Mechanics**: Core business logic sits at the center inside **Driving Ports** (Use Cases / Inbound APIs) and **Driven Ports** (Repositories / Outbound SPIs). External adapters implement or invoke these ports.
- **Trade-offs**:
  - *Pros*: 100% testable core in-memory; completely swappable persistence/protocols; framework-agnostic.
  - *Cons*: Significant mapping and interface boilerplate; higher cognitive barrier for teams accustomed to traditional CRUD.
- **When NOT to Use**:
  - Simple CRUD applications, admin panels, or lightweight microservices where data mapping layers add zero business value.

### 5.2 Model-View-Controller (MVC)
- **Problem Signature**: Need to separate user interface presentation from application state and user input handling in web/GUI systems.
- **Core Mechanics**: **Model** manages domain data and business rules; **View** renders output; **Controller** accepts user input and updates Model/View.
- **Trade-offs**:
  - *Pros*: Clean separation of UI from data; facilitates parallel development of UI and backend.
  - *Cons*: Massive View Controller (MVC) anti-pattern where business logic leaks into controllers.
- **When NOT to Use**:
  - In modern single-page applications (SPAs) or backend APIs where Component-Based architecture (React/Vue) or REST/GraphQL resource layers are more natural.

### 5.3 Domain-Driven Design (DDD)
- **Problem Signature**: Enterprise software with deeply complex, evolving business rules, rich domain invariants, and multiple business subdomains.
- **Core Mechanics**:
  - *Strategic*: Bounded Contexts, Ubiquitous Language, Context Mapping.
  - *Tactical*: Entities (identity), Value Objects (immutability), Aggregates (consistency boundary), Repositories, Domain Events.
- **Trade-offs**:
  - *Pros*: Unmatched alignment between business domain and software architecture; prevents domain model corruption.
  - *Cons*: Very high upfront design cost; excessive overhead for simple data stores.
- **When NOT to Use**:
  - For simple CRUD tools, data reporting pipelines, or projects lacking access to business domain experts.

### 5.4 Clean Architecture (Onion / Concentric Rings)
- **Problem Signature**: Large-scale enterprise systems requiring absolute separation between Enterprise Business Rules, Application Use Cases, Interface Adapters, and Frameworks/Drivers.
- **Core Mechanics**: Dependency Rule: source code dependencies must point inward only. Inner circles know nothing of outer circles.
- **Trade-offs**:
  - *Pros*: Highly decoupled; completely independent of frameworks and UI; maximum longevity.
  - *Cons*: Layer-to-layer data duplication (DTO to Entity to ViewModel); steep initial development overhead.
- **When NOT to Use**:
  - Small to mid-sized projects or startups optimizing for fast iteration and rapid product validation.

---

## 6. React Idiomatic Patterns (UI Component Composition)

React models UI as declarative functions of state. Prefer these idiomatic patterns over GoF class hierarchies, Higher-Order Components (HOCs), or prop drilling. See `docs/docs/idiomatic/react.md` and `examples/typescript/src/patterns/idiomatic/`.

### 6.1 Compound Components
- **Problem Signature**: Multi-part UI controls (Tabs, Accordions, Dialogs, Select menus) share coordinated state, causing fragile prop drilling or rigid configuration objects.
- **Core Mechanics**: A parent component manages shared state and exposes it via React Context; child subcomponents (`Tabs.Trigger`, `Tabs.Panel`) consume that Context implicitly (acting as an implicit Mediator/Composite).
- **Trade-offs**:
  - *Pros*: Flexible consumer layout; eliminates prop drilling; clean declarative JSX API.
  - *Cons*: Implicit Context dependency requires runtime guard errors if subcomponents are rendered outside their parent provider.
- **When NOT to Use**:
  - Simple atomic components with no shared state or subcomponent coordination.

### 6.2 Custom Hooks
- **Problem Signature**: Multiple unrelated components duplicate stateful logic or side effects (data fetching, pagination, form state, subscriptions).
- **Core Mechanics**: Encapsulate React hooks (`useState`, `useEffect`, `useCallback`) inside a `use*` function returning reactive state and actions—serving as a declarative functional Strategy/Observer without altering the component tree.
- **Trade-offs**:
  - *Pros*: Eliminates HOC "wrapper hell"; separates reactive state from Pure UI presentation; easily unit-testable.
  - *Cons*: Hook dependency arrays require discipline to avoid stale closures or redundant re-renders.
- **When NOT to Use**:
  - Pure stateless transformations or formatters (use plain TypeScript functions instead).

---

## 7. SOLID Principle-to-Pattern Mapping

Consult `docs/docs/principles/solid.md` for full diagrams and examples:

- **SRP (Single Responsibility Principle)**: Split multi-actor classes via **Facade**, **Mediator**, or **Hexagonal Ports & Adapters**.
- **OCP (Open/Closed Principle)**: Replace growing conditional ladders with **Strategy**, **Factory Method**, **Decorator**, **Observer**, or **Chain of Responsibility**.
- **LSP (Liskov Substitution Principle)**: Eliminate broken subclass overrides via composition (**Bridge**, **Strategy**), immutable types, or narrower shared contracts.
- **ISP (Interface Segregation Principle)**: Split fat interfaces into focused role interfaces; use **Adapter** when integrating external fat APIs.
- **DIP (Dependency Inversion Principle)**: Invert domain-to-infrastructure dependencies using domain-owned Port interfaces, **Repository**, and **Dependency Injection**.
