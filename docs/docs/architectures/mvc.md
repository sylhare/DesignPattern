---
id: mvc
title: Model-View-Controller (MVC)
sidebar_label: MVC Architecture
description: Comprehensive breakdown of Model-View-Controller architecture, component responsibilities, data flow, and reference implementations.
---

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

# Model-View-Controller (MVC)

**Model-View-Controller (MVC)** is an architectural pattern that separates an interactive application into three
interconnected components: **Model** (business logic and state), **View** (presentation format),
and **Controller** (input handling and coordination).

```escalidraw
{
  "elements": [
    {
      "id": "mvc_user",
      "type": "rectangle",
      "x": 120,
      "y": 40,
      "width": 180,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e3fafc",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "mvc_user_text",
      "type": "text",
      "x": 120,
      "y": 55,
      "width": 180,
      "height": 35,
      "text": "User / Client",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_controller",
      "type": "rectangle",
      "x": 480,
      "y": 40,
      "width": 180,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#fff3bf",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "mvc_controller_text",
      "type": "text",
      "x": 480,
      "y": 55,
      "width": 180,
      "height": 35,
      "text": "Controller",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_model",
      "type": "rectangle",
      "x": 480,
      "y": 280,
      "width": 180,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#e6fcf5",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "mvc_model_text",
      "type": "text",
      "x": 480,
      "y": 295,
      "width": 180,
      "height": 35,
      "text": "Model",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_view",
      "type": "rectangle",
      "x": 120,
      "y": 280,
      "width": 180,
      "height": 65,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#f3f0ff",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "roundness": { "type": 3 }
    },
    {
      "id": "mvc_view_text",
      "type": "text",
      "x": 120,
      "y": 295,
      "width": 180,
      "height": 35,
      "text": "View",
      "fontSize": 16,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_arr_action",
      "type": "arrow",
      "x": 300,
      "y": 72,
      "width": 180,
      "height": 0,
      "points": [[0, 0], [180, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "mvc_label_action",
      "type": "text",
      "x": 280,
      "y": 46,
      "width": 220,
      "height": 22,
      "text": "1. Issues action / command",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_arr_update",
      "type": "arrow",
      "x": 570,
      "y": 105,
      "width": 0,
      "height": 175,
      "points": [[0, 0], [0, 175]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "mvc_label_update",
      "type": "text",
      "x": 585,
      "y": 182,
      "width": 205,
      "height": 22,
      "text": "2. Updates state / invokes logic",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "left",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_arr_data",
      "type": "arrow",
      "x": 480,
      "y": 312,
      "width": 180,
      "height": 0,
      "points": [[0, 0], [-180, 0]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "mvc_label_data",
      "type": "text",
      "x": 280,
      "y": 322,
      "width": 220,
      "height": 22,
      "text": "3. Supplies data / state",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_arr_render",
      "type": "arrow",
      "x": 210,
      "y": 280,
      "width": 0,
      "height": 175,
      "points": [[0, 0], [0, -175]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "mvc_label_render",
      "type": "text",
      "x": 20,
      "y": 182,
      "width": 180,
      "height": 22,
      "text": "4. Renders presentation",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "right",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    },
    {
      "id": "mvc_arr_select",
      "type": "arrow",
      "x": 490,
      "y": 105,
      "width": 200,
      "height": 175,
      "points": [[0, 0], [-200, 175]],
      "strokeColor": "#1e1e1e",
      "strokeWidth": 2,
      "endArrowhead": "arrow"
    },
    {
      "id": "mvc_label_select",
      "type": "text",
      "x": 320,
      "y": 165,
      "width": 140,
      "height": 22,
      "text": "Selects view",
      "fontSize": 13,
      "fontFamily": 1,
      "textAlign": "center",
      "verticalAlign": "middle",
      "strokeColor": "#1e1e1e"
    }
  ]
}
```


## Problem Solved & Intent

In monolithic codebases, UI presentation code often gets tightly intertwined with database queries,
business validations, and user input decoding. This produces:
- **Spaghetti Code**: Changing a UI button or template inadvertently breaks underlying calculation logic.
- **Zero Reusability**: Domain logic cannot be reused across different clients (web, mobile, CLI, automated tests).
- **High Cognitive Load**: A single file handles rendering HTML/JSON, querying SQL, and validating form parameters.

MVC solves these challenges by establishing strict separation of concerns:
1. **Model** remains completely unaware of how its data is visually presented.
2. **View** focuses strictly on presentation and layout without business logic ("Pure UI").
3. **Controller** routes inputs to domain actions and selects the appropriate view.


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


## When to Use & When NOT to Use

### When to Use
- **Interactive Applications**: Web applications, CLI tools, and desktop applications with distinct user interfaces and user actions.
- **Multi-View Requirements**: Systems where the same underlying domain model must be rendered in multiple representations (e.g. HTML dashboard, JSON API, CSV export, CLI table).
- **Team Specialization**: Teams where UI/frontend designers and backend engineers work concurrently on separate layers without merge conflicts.

### When NOT to Use
- **Headless Backend Pipelines**: ETL jobs, streaming data pipelines, and message consumers with no presentation layer (prefer Hexagonal Architecture or Pipeline Pattern).
- **Modern Component-Driven Web Frontends**: In modern React, Vue, or Svelte, state and rendering are composed via declarative functional components and hooks rather than classic server-side MVC controllers.


## Polyglot Reference Implementations

<Tabs groupId="language">
<TabItem value="typescript" label="TypeScript" default>

```typescript
export interface Task {
  id: number;
  title: string;
  completed: boolean;
}

export class TaskModel {
  private tasks: Map<number, Task> = new Map();
  private nextId = 1;

  addTask(title: string): Task {
    const cleaned = title.trim();
    if (!cleaned) throw new Error('Task title cannot be empty.');
    const task: Task = { id: this.nextId++, title: cleaned, completed: false };
    this.tasks.set(task.id, task);
    return task;
  }

  getAllTasks(): Task[] { return Array.from(this.tasks.values()); }
  // ... toggleTask(taskId) mutates task.completed and enforces existence
}

export class TaskView {
  renderTaskList(tasks: Task[]): string {
    if (tasks.length === 0) return 'No tasks found.';
    return tasks.map(t => `${t.id}. [${t.completed ? 'x' : ' '}] ${t.title}`).join('\n');
  }
  renderMessage(message: string): string { return `SUCCESS: ${message}`; }
  renderError(error: string): string { return `ERROR: ${error}`; }
}

export class TaskController {
  constructor(private model: TaskModel, private view: TaskView) {}

  addTask(title: string): string {
    try {
      const task = this.model.addTask(title);
      return this.view.renderMessage(`Added task '${task.title}' with ID ${task.id}`);
    } catch (err: any) {
      return this.view.renderError(err.message);
    }
  }

  listTasks(): string { return this.view.renderTaskList(this.model.getAllTasks()); }
  // ... toggleTask(taskId) delegates to model and formats response via view
}
```

</TabItem>
<TabItem value="python" label="Python">

```python
from dataclasses import dataclass
from typing import Sequence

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
    # ... toggle_task(task_id) toggles completed flag or raises KeyError

class TaskView:
    def render_task_list(self, tasks: Sequence[Task]) -> str:
        if not tasks:
            return "No tasks found."
        return "\n".join(f"{t.id}. [{'x' if t.completed else ' '}] {t.title}" for t in tasks)

    def render_message(self, message: str) -> str: return f"SUCCESS: {message}"
    def render_error(self, error_message: str) -> str: return f"ERROR: {error_message}"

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
        return self._view.render_task_list(self._model.get_all_tasks())
    # ... toggle_task(task_id) delegates to model and formats via view
```

</TabItem>
</Tabs>

### Source & Test Files on GitHub

- Python Model: [`model.py`][1]
- Python View: [`view.py`][2]
- Python Controller: [`controller.py`][3]
- Python Tests: [`test_architectures.py`][4]


## Architectural Comparison

| Dimension         | MVC                                    | Hexagonal (Ports & Adapters)                            | DDD Tactical Slice                                |
| :---------------- | :------------------------------------- | :------------------------------------------------------ | :------------------------------------------------ |
| **Primary Scope** | Presentation & user interface layering | Decoupling domain core from all external infrastructure | Complex domain modeling, invariants, and events   |
| **Orchestrator**  | Controller                             | Application Service / Use Case                          | Aggregate Root & Domain Service                   |
| **Storage Role**  | Often tightly bound inside Model       | Driven Secondary Adapter via Outbound Port              | Repository interface managing Aggregate lifecycle |


## Further Reading & References

- [Martin Fowler, GUI Architectures (MVC, MVP, MVVM)][5]
- Martin Fowler, *Patterns of Enterprise Application Architecture* (Addison-Wesley, 2002)
- Trygve Reenskaug, *Thing-Model-View-Editor: An Example from a planningsystem* (Xerox PARC, 1979)

[1]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/mvc/model.py
[2]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/mvc/view.py
[3]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/src/design_patterns/architectures/mvc/controller.py
[4]: https://github.com/sylhare/DesignPattern/blob/master/examples/python/tests/test_architectures.py
[5]: https://martinfowler.com/eaaDev/uiArchs.html
