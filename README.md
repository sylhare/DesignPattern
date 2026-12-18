# Design Patterns

A modern polyglot repository showcasing classic and contemporary Design Patterns, Idiomatic Language Paradigms, Compound Synergies, and Architectural Layouts across 7 primary language toolchains and runtimes.

📖 **Live Documentation & Interactive Reference Hub**: [https://sylhare.github.io/DesignPattern/](https://sylhare.github.io/DesignPattern/)

---

## Table of Contents

- [Overview](#overview)
- [Repository Structure](#repository-structure)
- [Quick Start (Monorepo)](#quick-start-monorepo)
- [Language Project Quickstarts](#language-project-quickstarts)
  - [TypeScript & React 19](#typescript--react-19)
  - [Python 3.12+](#python-312)
  - [Go 1.23+](#go-123)
  - [Java 21 LTS](#java-21-lts)
  - [Kotlin 2.x](#kotlin-2x)
  - [Rust 2021](#rust-2021)
- [Documentation Development](#documentation-development)
- [Pattern & Architecture Catalog](#pattern--architecture-catalog)
  - [1. Core Principles](#1-core-principles)
  - [2. Creational Patterns (GoF)](#2-creational-patterns-gof)
  - [3. Structural Patterns (GoF)](#3-structural-patterns-gof)
  - [4. Behavioral Patterns (GoF)](#4-behavioral-patterns-gof)
  - [5. Concurrency Patterns](#5-concurrency-patterns)
  - [6. Idiomatic Language Patterns](#6-idiomatic-language-patterns)
  - [7. Pattern Synergies](#7-pattern-synergies)
  - [8. Architectural Layouts](#8-architectural-layouts)
  - [9. AI Design Advisor](#9-ai-design-advisor)
- [CI / Automation & Deployment](#ci--automation--deployment)
- [License](#license)

---

## Overview

This repository is a multi-language monorepo demonstrating idiomatic design pattern implementations across:

- **TypeScript & React** (`examples/typescript/`): TypeScript 5.x, React 19, Vite, and Vitest.
- **Python** (`examples/python/`): Python 3.12+, Hatchling, uv, and Pytest.
- **Go** (`examples/go/`): Go 1.23+, standard library idioms, and Testify.
- **Java** (`examples/java/`): Modern Java 21 LTS, Gradle (Kotlin DSL), JUnit 5, and AssertJ.
- **Kotlin** (`examples/kotlin/`): Kotlin 2.x, Gradle (Kotlin DSL), JUnit 5, and Kotest assertions.
- **Rust** (`examples/rust/`): Rust 2021 edition, Cargo, and native unit/integration tests.
- **Documentation Hub** (`docs/`): Production Docusaurus v3 site with Mermaid diagrams and polyglot code tabs.

---

## Repository Structure

```text
.
├── docs/                 # Docusaurus v3 polyglot documentation website
│   ├── docs/             # Markdown & MDX pattern specifications
│   ├── src/              # Custom React pages & CSS
│   └── docusaurus.config.ts # Configuration (baseUrl: /DesignPattern/)
├── examples/             # Polyglot design pattern implementations
│   ├── typescript/       # TypeScript 5.x & React 19 implementation with Vite & Vitest
│   ├── python/           # Python 3.12+ implementation with uv & pytest
│   ├── go/               # Go 1.23+ implementation with testify
│   ├── java/             # Modern Java 21 LTS implementation with Gradle
│   ├── kotlin/           # Kotlin 2.x implementation with Gradle
│   └── rust/             # Rust 2021 implementation with Cargo
├── Makefile              # Monorepo orchestration targets
└── .github/workflows/    # CI (test all stacks) & GitHub Pages deployment
    ├── ci.yml            # Tests all 6 language toolchains and docs build
    └── deploy-docs.yml   # Builds and deploys Docusaurus to GitHub Pages
```

---

## Quick Start (Monorepo)

A root `Makefile` provides unified targets to run the complete test suite across all languages or target specific stacks:

```bash
# Run tests for all languages (TypeScript, Python, Go, Rust, Java, Kotlin)
make test

# Run tests for specific language toolchains
make test-ts       # TypeScript / Vitest
make test-python   # Python / Pytest
make test-go       # Go / Testify
make test-rust     # Rust / Cargo
make test-java     # Java / Gradle
make test-kotlin   # Kotlin / Gradle
```

---

## Language Project Quickstarts

Each project can also be executed natively using its standard language toolchain:

### TypeScript & React 19

```bash
# Install dependencies
npm --prefix examples/typescript install

# Run Vitest test suite
npm --prefix examples/typescript test

# Run TypeScript typechecker
npm --prefix examples/typescript run typecheck
```

### Python 3.12+

```bash
# Run Pytest with uv
uv run --directory examples/python pytest

# Run tests with verbose output
uv run --directory examples/python pytest -v
```

### Go 1.23+

```bash
# Run all Go package tests
go -C examples/go test -v ./...

# Run specific package tests
go -C examples/go test -v ./pkg/patterns/behavioral/...
go -C examples/go test -v ./pkg/synergies/order_fulfillment/...
```

### Java 21 LTS

```bash
# Run JUnit 5 tests via Gradle wrapper
./examples/java/gradlew -p examples/java test

# Build project jar
./examples/java/gradlew -p examples/java build
```

### Kotlin 2.x

```bash
# Run JUnit 5 & Kotest tests via Gradle wrapper
./examples/kotlin/gradlew -p examples/kotlin test

# Build project jar
./examples/kotlin/gradlew -p examples/kotlin build
```

### Rust 2021

```bash
# Run Cargo test suite
cargo test --manifest-path examples/rust/Cargo.toml

# Run tests with output enabled
cargo test --manifest-path examples/rust/Cargo.toml -- --nocapture
```

---

## Documentation Development

The documentation hub is powered by **Docusaurus v3** with support for Mermaid diagrams, dark/light theme, search, and synchronized polyglot code tabs (`<Tabs groupId="language">`).

```bash
# Install documentation dependencies
npm --prefix docs install

# Start local development server with hot reload
npm --prefix docs start

# Create an optimized production build
npm --prefix docs run build

# Serve production build locally
npm --prefix docs run serve
```

Published documentation is automatically deployed to GitHub Pages at [https://sylhare.github.io/DesignPattern/](https://sylhare.github.io/DesignPattern/) via `.github/workflows/deploy-docs.yml`.

---

## Pattern & Architecture Catalog

### 1. Core Principles
- **SOLID**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion.
- **Law of Demeter (LoD)**: Principle of Least Knowledge, train-wreck chain call smells, and encapsulation refactoring.
- **Code Reduction & YAGNI**: Lean software design, flattening arrow anti-patterns, early returns, and replacing conditionals with polymorphism.

### 2. Creational Patterns (GoF)
- **Abstract Factory**: Create families of related or dependent objects without specifying concrete classes.
- **Builder**: Construct complex objects step-by-step; enforce invariant validation.
- **Factory Method**: Define an interface for object creation, letting subclasses determine the exact class to instantiate.
- **Prototype**: Clone existing pre-configured objects rather than creating new ones from scratch.
- **Singleton**: Ensure a class has only one thread-safe instance with global access.

### 3. Structural Patterns (GoF)
- **Adapter**: Translate incompatible interfaces into an interface a client expects.
- **Bridge**: Decouple an abstraction from its implementation so both can vary independently.
- **Composite**: Compose objects into tree structures to represent part-whole hierarchies uniformly.
- **Decorator**: Dynamically attach additional responsibilities to an object.
- **Facade**: Provide a unified, simplified high-level interface to a complex subsystem.
- **Flyweight**: Support huge numbers of fine-grained objects through intrinsic state sharing.
- **Proxy**: Provide a surrogate or placeholder for another object to control access, lazy load, or cache.

### 4. Behavioral Patterns (GoF)
- **Chain of Responsibility**: Pass requests along a chain of handlers until one handles it.
- **Command**: Encapsulate requests as objects, enabling parameterized queues, logging, and undo/redo.
- **Interpreter**: Define a grammar representation and an interpreter to evaluate expressions.
- **Iterator**: Provide sequential access to elements of an aggregate without exposing its underlying representation.
- **Mediator**: Define an object that encapsulates how a set of objects interact, reducing direct dependencies.
- **Memento**: Capture and externalize an object's internal state so it can be restored later without violating encapsulation.
- **Observer**: Define a one-to-many dependency so that when one object changes state, all dependents are notified.
- **State**: Allow an object to alter its behavior when its internal state changes.
- **Strategy**: Define a family of interchangeable algorithms, encapsulating each one.
- **Template Method**: Define the skeleton of an algorithm in a base class, deferring steps to subclasses.
- **Visitor**: Represent an operation to be performed on elements of an object structure without modifying the element classes.

### 5. Concurrency Patterns
- **Active Object**: Decouple method invocation from method execution via asynchronous queues.
- **Pipeline**: Connect concurrent processing stages with directional channels and backpressure.
- **Producer-Consumer**: Decouple task generation from task processing via thread-safe bounded buffers.
- **Read-Write Lock**: Allow concurrent readers or exclusive writer access to shared state.
- **Worker Pool**: Distribute tasks across a fixed pool of worker threads or goroutines.

### 6. Idiomatic Language Patterns
- **TypeScript**: Discriminated Unions, Exhaustiveness Checking (`assertNever`), Nominal Branding (`Brand<T, B>`).
- **React**: Compound Components (Context mediation) and Custom Hooks (Declarative state strategies).
- **Go**: Functional Options Pattern and Goroutine & Channel Pipelines.
- **Java**: Sealed Types, Record Pattern Matching deconstruction, and Virtual Threads (Project Loom).
- **Kotlin**: Class and Property Delegation (`by` keyword) and Type-Safe DSL Builders (`@DslMarker`).
- **Rust**: Typestate Pattern (compile-time state transitions), RAII Drop Guards, and the Newtype Pattern.
- **Python**: Parametrized Decorators (`@functools.wraps`), Generator Context Managers (`@contextmanager`), and Structural Subtyping with Protocols (`typing.Protocol`).

### 7. Pattern Synergies
- **Order Fulfillment Engine**: High-impact enterprise synergy consolidating **7 design patterns** (Builder, Strategy, Decorator, State, Command, Observer, Facade) into a cohesive, auditable order processing lifecycle implemented across all 6 language runtimes.

### 8. Architectural Layouts
- **Hexagonal Architecture (Ports & Adapters)**: Strict inward dependency rule, isolating domain core from driving/driven infrastructure.
- **Model-View-Controller (MVC)**: Clear decoupling of domain state (Model), presentation layout (View), and input orchestration (Controller).
- **Domain-Driven Design (DDD) Tactical Slice**: Value Objects, Entities, Aggregate Roots, Domain Events, and Repositories.

### 9. AI Design Advisor
- **Deterministic Decision Trees**: Algorithmic routing from design problem space to matching GoF, concurrency, and architectural patterns.
- **Smell-to-Pattern Matrix**: Diagnostic lookup table mapping 9 classic structural smells (God Class, Primitive Obsession, Feature Envy, Shotgun Surgery, etc.) to primary remedies, lightweight non-pattern alternatives, and overkill risks.

---

## CI / Automation & Deployment

All codebases and documentation are continuously validated via GitHub Actions:
- **CI Pipeline** (`.github/workflows/ci.yml`): Executes TypeScript Vitest, Go test, Python Pytest, Rust cargo test, Java Gradle test, Kotlin Gradle test, and Docusaurus production build on every push and pull request.
- **Docs Deployment** (`.github/workflows/deploy-docs.yml`): Automatically builds and deploys static documentation assets to GitHub Pages on every push to `master` (and `v2` when configured).

---

## License

This repository is maintained by DesignPattern Maintainers. Distributed under the MIT License.
