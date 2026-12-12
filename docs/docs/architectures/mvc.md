---
id: mvc
title: Model-View-Controller (MVC)
sidebar_label: MVC Architecture
description: Comprehensive breakdown of Model-View-Controller architecture, component responsibilities, data flow, and reference implementations.
---

# Model-View-Controller (MVC)

**Model-View-Controller (MVC)** is an architectural pattern that separates an interactive application into three interconnected components: **Model** (business logic and state), **View** (presentation format), and **Controller** (input handling and coordination).

```mermaid
flowchart TD
    User([User / Client]) -->|1. Issues action / command| Controller[Controller]
    Controller -->|2. Updates state / executes logic| Model[(Model)]
    Model -->|3. Supplies state / data| View[View]
    Controller -->|Selects view & passes model| View
    View -->|4. Renders output / presentation| User
```

---

## Component Responsibilities

### 1. The Model
- **Focus**: Business domain logic, validation rules, state representation.
- **Rules**:
  - Encapsulates domain invariants and transformations.
  - Strictly independent of UI rendering details (no HTML, CSS, or terminal formatting code).
  - Can be queried by the Controller or observed by the View.

### 2. The View
- **Focus**: Visual presentation, rendering, formatting, and layout.
- **Rules**:
  - Reads model state to construct presentation artifacts (HTML, JSON payloads, CLI tables).
  - Does not execute business calculations or alter core state directly ("Pure UI").
  - Formats domain primitives for human or external system consumption.

### 3. The Controller
- **Focus**: Receiving requests, decoding inputs, coordinating the Model, and delegating to the View.
- **Rules**:
  - Acts as the orchestrator between incoming requests and domain actions.
  - Validates request shape / input syntax, then invokes Model methods.
  - Selects the appropriate View to render based on the Model result.

---

## Reference Implementation (Python)

Below is the complete reference implementation from the repository showcasing clear decoupling between state (`TaskModel`), presentation (`TaskView`), and mediation (`TaskController`).

### 1. Model: Domain State & Business Rules
```python
from dataclasses import dataclass

@dataclass
class Task:
    id: int
    title: str
    completed: bool = False

class TaskModel:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def add_task(self, title: str) -> Task:
        cleaned = title.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty.")
        task = Task(id=self._next_id, title=cleaned, completed=False)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get_all_tasks(self) -> list[Task]:
        return list(self._tasks.values())

    def toggle_task(self, task_id: int) -> Task:
        if task_id not in self._tasks:
            raise KeyError(f"Task with id {task_id} not found.")
        task = self._tasks[task_id]
        task.completed = not task.completed
        return task
```

### 2. View: Pure Presentation Formatting
```python
from typing import Sequence

class TaskView:
    def render_task_list(self, tasks: Sequence[Task]) -> str:
        if not tasks:
            return "No tasks found."
        lines = [f"{t.id}. [{'x' if t.completed else ' '}] {t.title}" for t in tasks]
        return "\n".join(lines)

    def render_message(self, message: str) -> str:
        return f"SUCCESS: {message}"

    def render_error(self, error_message: str) -> str:
        return f"ERROR: {error_message}"
```

### 3. Controller: Orchestrating User Actions
```python
class TaskController:
    def __init__(self, model: TaskModel, view: TaskView) -> None:
        self._model = model
        self._view = view

    def add_task(self, title: str) -> str:
        try:
            task = self._model.add_task(title)
            return self._view.render_message(f"Added task '{task.title}' with ID {task.id}")
        except ValueError as err:
            return self._view.render_error(str(err))

    def list_tasks(self) -> str:
        tasks = self._model.get_all_tasks()
        return self._view.render_task_list(tasks)

    def toggle_task(self, task_id: int) -> str:
        try:
            task = self._model.toggle_task(task_id)
            state = "completed" if task.completed else "reopened"
            return self._view.render_message(f"Task {task.id} marked as {state}")
        except KeyError as err:
            return self._view.render_error(str(err))
```

---

## Architectural Comparison

| Dimension | MVC | Hexagonal (Ports & Adapters) | DDD Tactical Slice |
| :--- | :--- | :--- | :--- |
| **Primary Scope** | Presentation & user interface layering | Decoupling domain core from all external infrastructure | Complex domain modeling, invariants, and events |
| **Orchestrator** | Controller | Application Service / Use Case | Aggregate Root & Domain Service |
| **Storage Role** | Often tightly bound inside Model | Driven Secondary Adapter via Outbound Port | Repository interface managing Aggregate lifecycle |
