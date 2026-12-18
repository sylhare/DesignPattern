---
id: smell-to-pattern-matrix
title: Code Smell to Pattern Matrix
sidebar_label: Smell-to-Pattern Matrix
slug: /advisor-skill/smell-matrix
---

# Code Smell to Pattern Matrix

This quick reference lookup table maps structural code smells directly to matching GoF design patterns, concurrency paradigms, and architectural layouts.

For each smell, both the **Primary Pattern Remedy** and a **Lightweight Non-Pattern Alternative** are provided to prevent over-engineering.

---

## Quick Reference Diagnostic Matrix

| Code Smell | Core Symptoms | Layer Impacted | Primary Pattern Remedy | Lightweight Alternative | Overkill Risk (When NOT to apply) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **God Class / Large Class** | LOC > 500, >15 public methods, low cohesion | Application / Service | **Facade**, **Mediator**, **Strategy** | Extract focused helper functions or split module | If class is a stable setup script or CLI coordinator |
| **Long Method / High CC** | Method LOC > 40, CC > 10, deep nested branching | Domain / Business | **Strategy**, **Command**, **Template Method** | Extract private methods / early returns | If branches are 2 static cases that never change |
| **Primitive Obsession** | Raw strings/ints for domain concepts (Money, Email) | Domain Model | **Value Object (DDD)**, **Builder** | Type aliases, `type Email = string` | For purely internal glue scripts with no invariants |
| **Feature Envy** | Method calls getters of another class >3 times | Domain / Service | **Move Method**, **Visitor** | Pass whole object or compute at source | When external class is an immutable DTO |
| **Shotgun Surgery** | 1 business change forces edits across 7+ files | Cross-Cutting | **Observer**, **Facade**, **Mediator** | Centralize constants or config table | When coupling is intentional (e.g. schema migration) |
| **Divergent Change** | 1 class modified for unrelated business reasons | Domain / Infra | **Hexagonal (Ports & Adapters)**, **Bridge** | Separate into 2 cohesive files | In tiny microservices (under 200 LOC total) |
| **Inappropriate Intimacy** | Classes probe each other's private internals | Internal Modules | **Mediator**, **Adapter** | Public API contract / Law of Demeter | When classes are tightly coupled package peers |
| **Leaky Persistence** | SQL queries / ORM entities in core domain logic | Domain / Persistence | **Repository**, **Data Mapper**, **Ports & Adapters** | Separate query functions into data layer | Simple CRUD apps where domain logic is trivial |
| **Speculative Generality** | Interfaces with only 1 implementation, unused hooks | Architectural Core | **YAGNI Pruning (No Pattern)**, **Collapse Hierarchy** | Delete unused interfaces & inline code | Never — speculative complexity should always be pruned |

---

## Detailed Smell Breakdowns

### 1. God Class / Large Class
- **Detection Metric**: Lines of Code (LOC) > 500; Method count > 15; Imports > 10 distinct packages.
- **Problem**: Monolithic classes accumulate unrelated responsibilities, causing high cognitive load and merge conflicts.
- **Pattern Remedy**:
  - Use **Facade** to preserve a clean public API while delegating to extracted domain collaborators.
  - Use **Mediator** when the class primarily arbitrates complex interactions between peer components.
  - Use **Strategy** to extract branching algorithms into interchangeable policy objects.
- **Pragmatic Alternative**: Simply extract private methods into a plain standalone module of pure functions.

---

### 2. Long Method / Cyclomatic Complexity
- **Detection Metric**: Method LOC > 40; Cyclomatic Complexity (CC) > 10; Nesting depth > 3.
- **Problem**: Monolithic methods are nearly impossible to unit test thoroughly due to combinatorial branch paths.
- **Pattern Remedy**:
  - Use **Strategy** (Replace Conditional with Polymorphism) to encapsulate each branch as a first-class algorithm.
  - Use **Chain of Responsibility** when inputs pass through sequential validation or enrichment stages.
  - Use **Template Method** when multiple subclasses share an invariant workflow with specific hook customizations.
- **Pragmatic Alternative**: Use guard clauses (early returns) and extract helper functions with descriptive naming.

---

### 3. Primitive Obsession
- **Detection Metric**: Scattered regex checks for format validation; passing tuple pairs like `(amount: float, currency: str)`.
- **Problem**: Lack of type safety allows invalid domain states (negative money, malformed emails) to propagate silently.
- **Pattern Remedy**:
  - Use **Value Objects (DDD)**: Immutable instances that self-validate upon creation and implement structural equality.
  - Use **Builder Pattern**: For complex entities with multiple optional configuration fields and validation constraints.
- **Pragmatic Alternative**: In TypeScript, use branded types (`type Email = string & { readonly __brand: unique symbol }`). In Go, use custom type definitions (`type Currency string`).

---

### 4. Feature Envy
- **Detection Metric**: A method in Class `A` accesses more fields/methods of Class `B` than its own instance state.
- **Problem**: Logic is detached from the data it operates on, creating tight coupling and anemic models.
- **Pattern Remedy**:
  - Apply **Move Method** refactoring to move the logic directly onto the class holding the data.
  - Use **Visitor** when an operation must process an entire heterogeneous class hierarchy without polluting those classes.
- **Pragmatic Alternative**: Inline the computation into the caller or pass the entire contextual object.

---

### 5. Shotgun Surgery
- **Detection Metric**: Adding one business requirement or status requires 1–2 line edits across 5+ distinct files.
- **Problem**: Code lacks a single source of truth; changes carry high risk of missed updates.
- **Pattern Remedy**:
  - Use **Observer / Publish-Subscribe**: Core entities publish domain events; secondary reactions register as standalone listeners.
  - Use **Facade / Mediator**: Unify disparate operations behind an orchestrator.
- **Pragmatic Alternative**: Consolidate scattered logic into a single dictionary, lookup map, or configuration table.

---

### 6. Divergent Change
- **Detection Metric**: Single class repeatedly edited for completely different reasons (DB change, API format change, tax rule change).
- **Problem**: Blatant violation of Single Responsibility Principle; changes for one stakeholder risk breaking another.
- **Pattern Remedy**:
  - Use **Hexagonal Architecture (Ports & Adapters)**: Strict segregation of pure domain from infrastructure adapters.
  - Use **Bridge Pattern**: Decouple abstraction hierarchy from implementation hierarchy.
  - Use **Decorator Pattern**: Extract cross-cutting concerns (logging, caching, metrics) into composable wrappers.
- **Pragmatic Alternative**: Split into two files: `UserService.ts` (business rules) and `UserPersistence.ts` (storage).

---

### 7. Inappropriate Intimacy
- **Detection Metric**: Subclasses overriding private parent behavior; circular imports between modules; Law of Demeter violations.
- **Problem**: Tight coupling prevents either class from being modified or tested independently.
- **Pattern Remedy**:
  - Use **Mediator**: Funnel cross-component communication through a designated coordinator.
  - Use **Adapter**: Mediate incompatible interfaces cleanly.
  - **Replace Inheritance with Composition**: Inject collaborator instead of extending parent.
- **Pragmatic Alternative**: Restrict visibility (e.g. package-private, TypeScript `private`/`protected`) and expose explicit public contracts.

---

### 8. Leaky Persistence Abstraction
- **Detection Metric**: SQL strings, ORM query builders, or DB session handles passed into domain methods or UI controllers.
- **Problem**: Domain logic cannot be tested in-memory; changing databases requires rewriting business rules.
- **Pattern Remedy**:
  - Use **Repository Pattern**: Provide in-memory collection-like interface (`findById`, `save`) for domain aggregates.
  - Use **Hexagonal Architecture**: Declare Repository interfaces as driven ports in the domain layer.
- **Pragmatic Alternative**: Separate database query functions into a dedicated `data/` module returning plain domain records.

---

### 9. Speculative Generality
- **Detection Metric**: Abstract classes with exactly 1 subclass; interfaces with only 1 implementation; unused hooks and type parameters.
- **Problem**: Over-engineering increases code size, cognitive burden, and navigation friction for zero tangible benefit.
- **Pattern Remedy**:
  - **Collapse Hierarchy**: Merge the abstract base into the single concrete class.
  - **Inline Interface**: Delete the unused interface and reference the concrete class directly.
  - **YAGNI Pruning**: Delete dead hooks and speculative abstraction layers.
- **Pragmatic Alternative**: Write the simplest code that passes tests today. Introduce abstractions only when a second concrete variation is required.

---

## Source Skill & References on GitHub

This matrix mirrors the reference catalog shipped with the [`skills/design-pattern-advisor/`](https://github.com/sylhare/DesignPattern/tree/master/skills/design-pattern-advisor) skill:

- [`SKILL.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/SKILL.md) — Skill workflow and invocation protocol
- [`references/smell-catalog.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/references/smell-catalog.md) — Quantitative smell thresholds
- [`references/pattern-recommendations.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/references/pattern-recommendations.md) — Pattern selection criteria and trade-offs
- [`references/refactoring-recipes.md`](https://github.com/sylhare/DesignPattern/blob/master/skills/design-pattern-advisor/references/refactoring-recipes.md) — Step-by-step refactoring sequences

---

## Further Reading & References

- Martin Fowler — *Refactoring: Improving the Design of Existing Code* (2nd ed., Addison-Wesley, 2018)
- [Refactoring.Guru — Code Smells Catalog](https://refactoring.guru/refactoring/smells)
- Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides — *Design Patterns: Elements of Reusable Object-Oriented Software* (GoF, Addison-Wesley, 1994)
- Robert C. Martin — *Clean Architecture: A Craftsman's Guide to Software Structure and Design* (Prentice Hall, 2017)
