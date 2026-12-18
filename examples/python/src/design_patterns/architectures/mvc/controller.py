"""Controller layer: coordinates user commands, updates model, and requests rendering."""

from __future__ import annotations

from .model import TaskModel
from .view import TaskView


class TaskController:
    """Dispatches application actions between the TaskModel and TaskView."""

    def __init__(self, model: TaskModel, view: TaskView) -> None:
        self._model = model
        self._view = view

    def add_task(self, title: str) -> str:
        """Add a task and render confirmation or error."""
        try:
            task = self._model.add_task(title)
            return self._view.render_message(f"Added task '{task.title}' with ID {task.id}")
        except ValueError as err:
            return self._view.render_error(str(err))

    def list_tasks(self) -> str:
        """Fetch all tasks and render list view."""
        tasks = self._model.get_all_tasks()
        return self._view.render_task_list(tasks)

    def toggle_task(self, task_id: int) -> str:
        """Toggle task completion and render outcome."""
        try:
            task = self._model.toggle_task(task_id)
            state = "completed" if task.completed else "reopened"
            return self._view.render_message(f"Task {task.id} marked as {state}")
        except KeyError as err:
            return self._view.render_error(str(err).strip("'"))

    def delete_task(self, task_id: int) -> str:
        """Delete task and render outcome."""
        try:
            task = self._model.remove_task(task_id)
            return self._view.render_message(f"Deleted task '{task.title}'")
        except KeyError as err:
            return self._view.render_error(str(err).strip("'"))
