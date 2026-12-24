
from task_service import (
    load_tasks,
    add_task,
    toggle_task,
    delete_task
)

from datetime import date


def get_all_tasks():
    """Get all tasks from TaskFlow."""

    tasks = load_tasks()

    if not tasks:
        return "There are no tasks currently."

    return tasks


def get_pending_tasks():
    """Get all incomplete tasks."""

    tasks = load_tasks()

    pending = [
        task for task in tasks
        if not task.get("completed", False)
    ]

    if not pending:
        return "There are no pending tasks."

    return pending


def get_overdue_tasks():
    """Get all overdue tasks."""

    tasks = load_tasks()

    overdue = []

    for task in tasks:

        if task.get("completed", False):
            continue

        due_date = task.get("due_date", "")

        if not due_date:
            continue

        try:
            if date.fromisoformat(due_date) < date.today():
                overdue.append(task)

        except ValueError:
            continue

    if not overdue:
        return "There are no overdue tasks."

    return overdue


def create_new_task(
    title: str,
    priority: str = "Medium",
    category: str = "General",
    description: str = "",
    due_date: str = ""
):
    """Create a new task in TaskFlow."""

    tasks = load_tasks()

    try:
        task = add_task(
            tasks,
            title,
            priority,
            due_date,
            description,
            category
        )

        return f"Task created successfully: {task}"

    except (ValueError, RuntimeError) as error:
        return f"Unable to create task: {error}"


def complete_task(task_id: int):
    """Mark a task as completed."""

    tasks = load_tasks()

    success = toggle_task(tasks, task_id)

    if success:
        return f"Task {task_id} status updated successfully."

    return f"Task {task_id} was not found."


def remove_task(task_id: int):
    """Delete a task from TaskFlow."""

    tasks = load_tasks()

    success = delete_task(tasks, task_id)

    if success:
        return f"Task {task_id} deleted successfully."

    return f"Task {task_id} was not found."
