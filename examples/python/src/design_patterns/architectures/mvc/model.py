"""Model layer: state representation and business logic."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Task:
    """Task item entity."""

    id: int
    title: str
    completed: bool = False


class TaskModel:
    """Manages collection of tasks and domain state transformations."""

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def add_task(self, title: str) -> Task:
        """Add a new task with unique autoincremented ID."""
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("Task title cannot be empty.")

        task = Task(id=self._next_id, title=cleaned_title, completed=False)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get_task(self, task_id: int) -> Task:
        """Retrieve task by ID or raise KeyError."""
        if task_id not in self._tasks:
            raise KeyError(f"Task with id {task_id} not found.")
        return self._tasks[task_id]

    def get_all_tasks(self) -> list[Task]:
        """Return list of all tasks in insertion order."""
        return list(self._tasks.values())

    def toggle_task(self, task_id: int) -> Task:
        """Toggle task completion status."""
        task = self.get_task(task_id)
        task.completed = not task.completed
        return task

    def remove_task(self, task_id: int) -> Task:
        """Delete task from model."""
        if task_id not in self._tasks:
            raise KeyError(f"Task with id {task_id} not found.")
        return self._tasks.pop(task_id)
