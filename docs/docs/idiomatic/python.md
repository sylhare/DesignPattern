---
id: python
title: Python Idiomatic Patterns
sidebar_label: Python
description: "Modern Pythonic design patterns: Parametrized Decorators, Generator Context Managers, and Structural Protocols."
---

# Python Idiomatic Patterns

Python balances dynamic flexibility with modern static type checking (via PEP 544 and `typing`). Rather than replicating rigid object-oriented class hierarchies, idiomatic Python leverages first-class functions, generators, and structural subtyping to solve classic architectural problems with minimal boilerplate.

---

## 1. Parametrized Decorators (`@functools.wraps`)

### Intent & Problem
In traditional object-oriented designs, extending or intercepting behavior across disparate methods requires creating Decorator classes, Dynamic Proxies, or Aspect-Oriented Programming (AOP) pointcuts. In Python, functions and methods are first-class citizens.

The **Decorator Pattern** in Python wraps functions or methods using `@decorator` syntax. Using `@functools.wraps`, decorators preserve the original function's metadata (docstrings, function name, annotations).

### Implementation

> Source: [`examples/python/src/design_patterns/patterns/idiomatic/decorators.py`](https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/idiomatic/decorators.py)

```python
import functools, time
from typing import Any, Callable, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])

def retry(
    max_attempts: int = 3,
    delay: float = 0.01,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """Parametrized retry decorator preserving signature/docstrings via @functools.wraps."""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_err: BaseException | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as err:
                    last_err = err
                    if attempt < max_attempts and delay > 0:
                        time.sleep(delay)
            raise last_err if last_err is not None else RuntimeError("Retry failed")
        return cast(F, wrapper)
    return decorator

# ... see source for backoff_factor support and @timing telemetry decorator
```

### Comparison to GoF Patterns
- **GoF Decorator Pattern**: In GoF, every decorator is a class inheriting from a shared component interface and wrapping another instance. In Python, decorators wrap any callable directly at declaration time, avoiding deep class hierarchies and adapter boilerplate.

### When to Use & When NOT to Use

#### When to Use
- Reusable cross-cutting concerns (retries, execution timing, rate limiting, logging, caching) applied across disparate functions.
- Preserving function introspection, docstrings, and type annotations via `@functools.wraps`.

#### When NOT to Use
- Complex, stateful lifecycle management requiring explicit cleanup or mutation (prefer Context Managers).

---

## 2. Generator Context Managers (`@contextmanager`)

### Intent & Problem
Resource management (file handles, database transactions, environment overrides, lock acquisition) requires guaranteed execution of cleanup logic. Writing full context manager classes with `__enter__` and `__exit__` methods introduces boilerplate for simple bracket patterns.

The `@contextlib.contextmanager` decorator converts a simple generator function with a `yield` statement into a complete context manager.

### Implementation

> Source: [`examples/python/src/design_patterns/patterns/idiomatic/context_managers.py`](https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/idiomatic/context_managers.py)

```python
from contextlib import contextmanager
from typing import Generator, Protocol

class TransactionalResource(Protocol):
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

@contextmanager
def managed_transaction(
    resource: TransactionalResource,
) -> Generator[TransactionalResource, None, None]:
    """Commits on clean exit, rolls back on exception."""
    try:
        yield resource
        resource.commit()
    except Exception:
        resource.rollback()
        raise

# ... see source for timed_block() telemetry context manager
```

### Usage

```python
with managed_transaction(db_session):
    db_session.update_user(user_id, status="ACTIVE")
    # If an exception occurs here, rollback() is guaranteed!
```

### Comparison to GoF Patterns
- **GoF Template Method**: In GoF, invariant setup and teardown steps surround a primitive operation via subclassing. Python context managers encapsulate the setup/teardown bracket into a reusable context manager without forcing inheritance.

### When to Use & When NOT to Use

#### When to Use
- Bounded setup and teardown operations (database transaction rollback/commit, tempfile cleanup, mock patching).
- Timing and telemetry collection around arbitrary code blocks (`with timed_block(...)`).

#### When NOT to Use
- Stateful resources requiring complex multiple methods or re-entrant lifecycle coordination (write a dedicated class with `__enter__` and `__exit__`).

---

## 3. Structural Subtyping with Protocols (`typing.Protocol`)

### Intent & Problem
In classic Python, duck typing ("if it walks like a duck, it's a duck") allowed high flexibility but offered no static type safety. Conversely, Abstract Base Classes (ABCs) require explicit nominal inheritance, creating rigid coupling between domain classes and framework packages.

**PEP 544 Protocols** enable **structural subtyping** (static duck typing). A class satisfies a `Protocol` simply by implementing its methods and attributes—no explicit inheritance or base class registration required. Decorating with `@runtime_checkable` allows `isinstance()` checks at runtime.

### Implementation

> Source: [`examples/python/src/design_patterns/patterns/idiomatic/protocols.py`](https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/patterns/idiomatic/protocols.py)

```python
from typing import Any, Protocol, runtime_checkable

@runtime_checkable
class Renderable(Protocol):
    def render(self) -> str: ...

class Article:
    """Satisfies Renderable structurally without inheriting from it."""
    def __init__(self, title: str, content: str, author: str) -> None:
        self.title, self.content, self.author = title, content, author

    def render(self) -> str:
        return f"# {self.title}\nBy {self.author}\n\n{self.content}"

def export_rendered(item: Renderable) -> str:
    return item.render()
```

### Why Python Provides This Idiom
Protocols allow Python developers to preserve the idiomatic dynamic duck-typing philosophy while gaining static analysis and autocomplete support in tools like `mypy` and `pyright`.

### Comparison to GoF Patterns
- **GoF Strategy / Interface Segregation**: In Java or C++, implementing a Strategy requires inheriting from an interface. With Python Protocols, third-party libraries and existing domain models can be used as strategies without modifying their source code or injecting adapter classes.

### When to Use & When NOT to Use

#### When to Use
- Defining lightweight contracts for consumers without coupling concrete classes to framework base classes.
- Decoupling domain models from third-party libraries using static duck typing (PEP 544).

#### When NOT to Use
- Internal implementation inheritance where code sharing and default method implementations are required (prefer Abstract Base Classes or composition).

---

## Further Reading & References

- **Python PEPs**: [PEP 318 — Decorators for Functions and Methods](https://peps.python.org/pep-0318/), [PEP 343 — The `with` Statement](https://peps.python.org/pep-0343/), [PEP 544 — Protocols: Structural subtyping](https://peps.python.org/pep-0544/).
- **Python Documentation**: [`functools.wraps`](https://docs.python.org/3/library/functools.html#functools.wraps) and [`contextlib.contextmanager`](https://docs.python.org/3/library/contextlib.html#contextlib.contextmanager).
