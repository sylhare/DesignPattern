"""View layer: formatting and presentation rendering."""

from __future__ import annotations

from collections.abc import Sequence

from .model import Task


class TaskView:
    """Renders tasks and system status messages for display."""

    def render_task_list(self, tasks: Sequence[Task]) -> str:
        """Render a formatted bullet list of tasks with completion marks."""
        if not tasks:
            return "No tasks found."

        lines = []
        for task in tasks:
            status = "[x]" if task.completed else "[ ]"
            lines.append(f"{task.id}. {status} {task.title}")
        return "\n".join(lines)

    def render_task(self, task: Task) -> str:
        """Render a single task detail line."""
        status = "COMPLETED" if task.completed else "PENDING"
        return f"Task #{task.id}: {task.title} [{status}]"

    def render_message(self, message: str) -> str:
        """Render an informative action notification."""
        return f"SUCCESS: {message}"

    def render_error(self, error_message: str) -> str:
        """Render an error notice."""
        return f"ERROR: {error_message}"
