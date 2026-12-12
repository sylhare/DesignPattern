# Design Patterns

A modern polyglot repository showcasing classic and contemporary Design Patterns implemented across multiple programming languages.

## Overview

This repository has been modernized into a multi-language monorepo demonstrating idiomatic design pattern implementations across:

- **TypeScript** (`typescript/`): TypeScript 5.x, React 19, Vite, and Vitest.
- **Python** (`python/`): Python 3.12+, Hatchling, uv, and Pytest.
- **Go** (`go/`): Go 1.23+, standard library idioms, and Testify.
- **Java** (`java/`): Java 21 LTS, Gradle (Kotlin DSL), JUnit 5, and AssertJ.
- **Kotlin** (`kotlin/`): Kotlin 2.x, Gradle (Kotlin DSL), JUnit 5, and Kotest assertions.
- **Rust** (`rust/`): Rust 2021 edition, Cargo, and native tests.
- **Legacy** (`Pattern/`): Original legacy Java reference implementations preserved for comparison.

---

## Repository Structure

```text
.
├── typescript/        # TypeScript & React 19 implementation with Vite & Vitest
├── python/            # Python 3.12+ implementation with uv & pytest
├── go/                # Go 1.23+ implementation with testify
├── java/              # Modern Java 21 implementation with Gradle
├── kotlin/            # Kotlin 2.x implementation with Gradle
├── rust/              # Rust implementation with Cargo
├── Pattern/           # Legacy Java reference implementations
├── Makefile           # Monorepo orchestration targets
└── .github/workflows/ # GitHub Actions CI pipeline
```

---

## Quick Start

A root `Makefile` provides unified targets to run tests across all languages or target specific stacks:

```bash
# Run tests for all languages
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

## Design Pattern Categories

### Creational Patterns
Deal with object creation mechanisms to create objects in a manner suitable to the situation:
- Factory Method & Abstract Factory
- Builder
- Prototype
- Singleton

### Structural Patterns
Ease design by identifying simple ways to realize relationships between entities:
- Adapter
- Bridge
- Composite
- Decorator
- Facade
- Flyweight
- Proxy

### Behavioral Patterns
Identify common communication patterns between objects and realize them:
- Chain of Responsibility
- Command
- Interpreter
- Iterator
- Mediator
- Memento
- Observer
- State
- Strategy
- Template Method
- Visitor

---

## CI / Automation

All implementations are continuously verified via GitHub Actions (`.github/workflows/ci.yml`) on every pull request and push to main.
