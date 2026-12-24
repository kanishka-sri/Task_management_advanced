
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime, date


# ==========================================
# CONFIGURATION
# ==========================================

FILE = Path(__file__).with_name("tasks.json")

VALID_PRIORITIES = {"High", "Medium", "Low"}

DATE_FORMAT = "%Y-%m-%d"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def current_timestamp():
    """Return the current date and time."""

    return datetime.now().isoformat(timespec="seconds")


def validate_title(title):
    """Validate task title."""

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty.")

    return title.strip()


def validate_priority(priority):
    """Validate task priority."""

    if priority not in VALID_PRIORITIES:
        raise ValueError("Priority must be High, Medium or Low.")

    return priority


def validate_due_date(due_date):
    """Validate the task due date."""

    if not due_date:
        return ""

    try:
        date.fromisoformat(due_date)
        return due_date

    except (ValueError, TypeError):
        raise ValueError("Due date must use YYYY-MM-DD format.")


# ==========================================
# LOAD TASKS
# ==========================================

def load_tasks():
    """Load tasks from JSON storage."""

    if not FILE.exists():
        return []

    try:
        with open(FILE, "r", encoding="utf-8") as file:
            tasks = json.load(file)

        if not isinstance(tasks, list):
            raise ValueError("Task data must be a list.")

        for index, task in enumerate(tasks, start=1):

            if not isinstance(task, dict):
                raise ValueError("Invalid task record found.")

            task.setdefault("id", index)

            task.setdefault(
                "title",
                task.get("name", "Untitled")
            )

            task.setdefault("priority", "Medium")
            task.setdefault("due_date", "")
            task.setdefault("completed", False)

            task.setdefault(
                "created_at",
                current_timestamp()
            )

            task.setdefault("description", "")
            task.setdefault("category", "General")

            task.setdefault(
                "completed_at",
                None
            )

        return tasks

    except (json.JSONDecodeError, OSError, ValueError) as error:

        raise RuntimeError(
            f"Unable to load tasks: {error}"
        ) from error


# ==========================================
# SAVE TASKS
# ==========================================

def save_tasks(tasks):
    """Safely save tasks using atomic file replacement."""

    if not isinstance(tasks, list):
        raise ValueError("Tasks must be provided as a list.")

    temp_path = None

    try:

        FILE.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=FILE.parent,
            delete=False,
            suffix=".tmp"
        ) as temp_file:

            json.dump(
                tasks,
                temp_file,
                indent=4,
                ensure_ascii=False
            )

            temp_file.flush()
            os.fsync(temp_file.fileno())

            temp_path = Path(temp_file.name)

        os.replace(temp_path, FILE)

    except (OSError, TypeError, ValueError) as error:

        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)

        raise RuntimeError(
            f"Unable to save tasks: {error}"
        ) from error


# ==========================================
# ID GENERATION
# ==========================================

def get_next_id(tasks):
    """Generate the next unique task ID."""

    if not tasks:
        return 1

    return max(
        int(task["id"]) for task in tasks
    ) + 1


# ==========================================
# CREATE TASK
# ==========================================

def add_task(
    tasks,
    title,
    priority,
    due_date="",
    description="",
    category="General"
):
    """Create a new task."""

    title = validate_title(title)

    priority = validate_priority(priority)

    due_date = validate_due_date(due_date)

    if not isinstance(description, str):
        raise ValueError("Description must be text.")

    if not isinstance(category, str) or not category.strip():
        raise ValueError("Category cannot be empty.")

    task = {
        "id": get_next_id(tasks),
        "title": title,
        "description": description.strip(),
        "category": category.strip(),
        "priority": priority,
        "due_date": due_date,
        "completed": False,
        "created_at": current_timestamp(),
        "completed_at": None
    }

    tasks.append(task)

    save_tasks(tasks)

    return task


# ==========================================
# READ TASK
# ==========================================

def get_task_by_id(tasks, task_id):
    """Find a task using its ID."""

    for task in tasks:

        if task["id"] == task_id:
            return task

    return None


# ==========================================
# UPDATE TASK
# ==========================================

def update_task(
    tasks,
    task_id,
    title,
    priority,
    due_date="",
    description=None,
    category=None
):
    """Update an existing task."""

    task = get_task_by_id(tasks, task_id)

    if task is None:
        return False

    task["title"] = validate_title(title)

    task["priority"] = validate_priority(priority)

    task["due_date"] = validate_due_date(due_date)

    if description is not None:
        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        task["description"] = description.strip()

    if category is not None:
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category cannot be empty.")

        task["category"] = category.strip()

    save_tasks(tasks)

    return True


# ==========================================
# DELETE TASK
# ==========================================

def delete_task(tasks, task_id):
    """Delete a task using its ID."""

    task = get_task_by_id(tasks, task_id)

    if task is None:
        return False

    tasks.remove(task)

    save_tasks(tasks)

    return True


# ==========================================
# COMPLETION STATUS
# ==========================================

def toggle_task(tasks, task_id):
    """Toggle task completion status."""

    task = get_task_by_id(tasks, task_id)

    if task is None:
        return False

    task["completed"] = not task["completed"]

    task["completed_at"] = (
        current_timestamp()
        if task["completed"]
        else None
    )

    save_tasks(tasks)

    return True


# ==========================================
# TASK STATISTICS
# ==========================================

def get_task_statistics(tasks):
    """Calculate task statistics."""

    total = len(tasks)

    completed = sum(
        task["completed"] for task in tasks
    )

    pending = total - completed

    overdue = sum(
        bool(
            not task["completed"]
            and task.get("due_date")
            and date.fromisoformat(
                task["due_date"]
            ) < date.today()
        )
        for task in tasks
    )

    high_priority = sum(
        task["priority"] == "High"
        for task in tasks
    )

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "overdue": overdue,
        "high_priority": high_priority,
        "completion_rate": (
            completed / total * 100
            if total else 0
        )
    }
