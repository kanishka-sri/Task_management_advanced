
import json
import os

FILE_NAME = "tasks.json"


def load_tasks():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_tasks():
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)


tasks = load_tasks()


def add_task():
    name = input("Enter task name: ").strip()

    if not name:
        print("Task name cannot be empty.")
        return

    tasks.append({"name": name, "completed": False})
    save_tasks()
    print("Task saved successfully!")


def view_tasks():
    if not tasks:
        print("No tasks available.")
        return

    print("\n--- Saved Tasks ---")

    for i, task in enumerate(tasks, start=1):
        status = "Completed" if task["completed"] else "Pending"
        print(f"{i}. {task['name']} - {status}")


def update_task():
    view_tasks()

    if not tasks:
        return

    try:
        number = int(input("Enter task number: "))

        if 1 <= number <= len(tasks):
            name = input("Enter new task name: ").strip()

            if name:
                tasks[number - 1]["name"] = name
                save_tasks()
                print("Task updated successfully!")
            else:
                print("Task name cannot be empty.")
        else:
            print("Invalid task number.")

    except ValueError:
        print("Enter a valid number.")


def delete_task():
    view_tasks()

    if not tasks:
        return

    try:
        number = int(input("Enter task number to delete: "))

        if 1 <= number <= len(tasks):
            removed = tasks.pop(number - 1)
            save_tasks()
            print(f"Deleted: {removed['name']}")
        else:
            print("Invalid task number.")

    except ValueError:
        print("Enter a valid number.")


def complete_task():
    view_tasks()

    if not tasks:
        return

    try:
        number = int(input("Enter task number to complete: "))

        if 1 <= number <= len(tasks):
            tasks[number - 1]["completed"] = True
            save_tasks()
            print("Task completed!")
        else:
            print("Invalid task number.")

    except ValueError:
        print("Enter a valid number.")


while True:
    print("\n===== ADVANCED TASK MANAGER =====")
    print("1. Add Task")
    print("2. View Tasks")
    print("3. Update Task")
    print("4. Delete Task")
    print("5. Complete Task")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_task()
    elif choice == "2":
        view_tasks()
    elif choice == "3":
        update_task()
    elif choice == "4":
        delete_task()
    elif choice == "5":
        complete_task()
    elif choice == "6":
        print("Tasks saved. Goodbye!")
        break
    else:
        print("Invalid choice.")
