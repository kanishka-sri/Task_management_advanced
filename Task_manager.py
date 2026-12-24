
import json
from pathlib import Path
from datetime import datetime, date

FILE_NAME = Path(__file__).with_name("tasks.json")


# Load tasks from JSON file
def load_tasks():
    if not FILE_NAME.exists():
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            saved_tasks = json.load(file)

        if not isinstance(saved_tasks, list):
            print("Invalid task file format. Starting with an empty list.")
            return []

        # Upgrade older task records without losing existing tasks
        for index, task in enumerate(saved_tasks, start=1):
            task.setdefault("id", index)
            task.setdefault("title", task.get("name", "Untitled task"))
            task.setdefault("priority", "Medium")
            task.setdefault("due_date", "")
            task.setdefault("completed", False)
            task.setdefault(
                "created_at",
                datetime.now().strftime("%Y-%m-%d %H:%M")
            )

        return saved_tasks

    except (json.JSONDecodeError, OSError):
        print("Could not read tasks.json. Please check the file.")
        return []


tasks = load_tasks()


# Save tasks to JSON file
def save_tasks():
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4)


def get_next_id():
    if not tasks:
        return 1
    return max(task["id"] for task in tasks) + 1


def find_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def get_due_date():
    while True:
        value = input("Enter due date (YYYY-MM-DD, or press Enter to skip): ").strip()

        if not value:
            return ""

        try:
            date.fromisoformat(value)
            return value
        except ValueError:
            print("Invalid date. Example: 2026-12-30")


def display_tasks(task_list):
    if not task_list:
        print("\nNo tasks found.")
        return

    print("\n" + "=" * 85)
    print(f"{'ID':<5}{'TASK':<25}{'PRIORITY':<12}{'DUE DATE':<15}{'STATUS':<15}")
    print("=" * 85)

    for task in task_list:
        status = "Completed" if task["completed"] else "Pending"

        print(
            f"{task['id']:<5}"
            f"{task['title'][:23]:<25}"
            f"{task['priority']:<12}"
            f"{task['due_date'] or '-':<15}"
            f"{status:<15}"
        )

    print("=" * 85)


# Add a new task
def add_task():
    print("\n--- ADD NEW TASK ---")

    title = input("Enter task name: ").strip()

    if not title:
        print("Task name cannot be empty.")
        return

    print("Priority: 1. High  2. Medium  3. Low")
    priority_choice = input("Choose priority: ").strip()

    priorities = {
        "1": "High",
        "2": "Medium",
        "3": "Low"
    }

    priority = priorities.get(priority_choice)

    if priority is None:
        print("Invalid priority.")
        return

    due_date = get_due_date()

    new_task = {
        "id": get_next_id(),
        "title": title,
        "priority": priority,
        "due_date": due_date,
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    tasks.append(new_task)
    save_tasks()

    print("Task added and saved successfully!")


# View all tasks
def view_tasks():
    print("\n--- ALL TASKS ---")
    display_tasks(tasks)


# Update an existing task
def update_task():
    view_tasks()

    if not tasks:
        return

    try:
        task_id = int(input("\nEnter task ID to update: "))
    except ValueError:
        print("Please enter a valid ID.")
        return

    task = find_task(task_id)

    if task is None:
        print("Task not found.")
        return

    print("Press Enter to keep the existing value.")

    new_title = input(f"Task name [{task['title']}]: ").strip()

    if new_title:
        task["title"] = new_title

    print("Priority: 1. High  2. Medium  3. Low")
    new_priority = input(
        f"New priority [{task['priority']}] (1/2/3): "
    ).strip()

    priorities = {"1": "High", "2": "Medium", "3": "Low"}

    if new_priority:
        if new_priority not in priorities:
            print("Invalid priority. Update cancelled.")
            return
        task["priority"] = priorities[new_priority]

    print(f"Current due date: {task['due_date'] or 'Not set'}")
    new_due_date = input(
        "New due date (YYYY-MM-DD, Enter to keep, none to clear): "
    ).strip()

    if new_due_date.lower() == "none":
        task["due_date"] = ""
    elif new_due_date:
        try:
            date.fromisoformat(new_due_date)
            task["due_date"] = new_due_date
        except ValueError:
            print("Invalid date. Update cancelled.")
            return

    save_tasks()
    print("Task updated successfully!")


# Delete a task
def delete_task():
    view_tasks()

    if not tasks:
        return

    try:
        task_id = int(input("\nEnter task ID to delete: "))
    except ValueError:
        print("Enter a valid ID.")
        return

    task = find_task(task_id)

    if task is None:
        print("Task not found.")
        return

    confirm = input(f"Delete '{task['title']}'? (yes/no): ").lower()

    if confirm == "yes":
        tasks.remove(task)
        save_tasks()
        print("Task deleted successfully!")
    else:
        print("Deletion cancelled.")


# Change task completion status
def change_status():
    view_tasks()

    if not tasks:
        return

    try:
        task_id = int(input("\nEnter task ID: "))
    except ValueError:
        print("Enter a valid ID.")
        return

    task = find_task(task_id)

    if task is None:
        print("Task not found.")
        return

    task["completed"] = not task["completed"]
    save_tasks()

    print(f"Task marked as {'Completed' if task['completed'] else 'Pending'}!")


# Search tasks
def search_tasks():
    keyword = input("\nEnter task name to search: ").strip().lower()

    if not keyword:
        print("Please enter a search term.")
        return

    results = [
        task for task in tasks
        if keyword in task["title"].lower()
    ]

    print(f"\nSearch results: {len(results)}")
    display_tasks(results)


# Filter tasks by status
def filter_tasks():
    print("\n1. Pending tasks")
    print("2. Completed tasks")

    choice = input("Choose filter: ").strip()

    if choice == "1":
        results = [task for task in tasks if not task["completed"]]
    elif choice == "2":
        results = [task for task in tasks if task["completed"]]
    else:
        print("Invalid choice.")
        return

    display_tasks(results)


# Display task statistics
def show_statistics():
    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    pending = total - completed

    high_priority = sum(
        task["priority"] == "High" for task in tasks
    )

    print("\n====== TASK STATISTICS ======")
    print(f"Total tasks      : {total}")
    print(f"Completed tasks  : {completed}")
    print(f"Pending tasks    : {pending}")
    print(f"High priority    : {high_priority}")

    if total:
        percentage = (completed / total) * 100
        print(f"Completion rate  : {percentage:.1f}%")

    print("=============================")


# Main application
def main():
    while True:
        print("\n====================================")
        print("     ADVANCED TASK MANAGEMENT SYSTEM")
        print("====================================")
        print("1. Add Task")
        print("2. View All Tasks")
        print("3. Update Task")
        print("4. Delete Task")
        print("5. Change Task Status")
        print("6. Search Tasks")
        print("7. Filter Tasks")
        print("8. View Statistics")
        print("9. Exit")
        print("====================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_task()
        elif choice == "2":
            view_tasks()
        elif choice == "3":
            update_task()
        elif choice == "4":
            delete_task()
        elif choice == "5":
            change_status()
        elif choice == "6":
            search_tasks()
        elif choice == "7":
            filter_tasks()
        elif choice == "8":
            show_statistics()
        elif choice == "9":
            print("All changes are saved. Thank you!")
            break
        else:
            print("Invalid choice. Select from 1 to 9.")


if __name__ == "__main__":
    main()
