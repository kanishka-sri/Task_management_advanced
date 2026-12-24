# Advanced Task Management System

## Project Overview

The Advanced Task Management System is a Python-based application designed to help users organize, track and manage their daily activities efficiently.

The application provides a command-line interface and a graphical web dashboard built using Streamlit. It supports task creation, updating, deletion, completion tracking, priority management, due dates, searching, filtering and data export.

## Objectives

- Simplify daily task management.
- Track pending and completed activities.
- Organize tasks based on priority.
- Store task information permanently.
- Provide a dashboard for monitoring task progress.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web dashboard |
| JSON | Persistent data storage |
| Pandas | Data processing and CSV export |
| pathlib | File path management |
| datetime | Task timestamps and date validation |

## Key Features

1. Create new tasks.
2. View all saved tasks.
3. Update task information.
4. Delete unwanted tasks.
5. Mark tasks as completed or pending.
6. Assign High, Medium or Low priority.
7. Set task due dates.
8. Search tasks by name.
9. Filter tasks by completion status.
10. Display task statistics and completion progress.
11. Export task information to CSV.
12. Automatically save and load data using JSON.

## System Architecture

User → Streamlit Dashboard → Python Application Logic → JSON File Storage

## Data Storage

Tasks are stored in a JSON file named `tasks.json`. Each task contains:

- Task ID
- Task title
- Priority
- Due date
- Completion status
- Creation timestamp

## Installation

Install the required packages:

```bash
python -m pip install streamlit pandas
```

## Execution

Run the dashboard:

```bash
python -m streamlit run app.py
```

## Project Structure

```text
Task_Management_advanced/
│
├── app.py
├── Task_Manager.py
├── tasks.json
└── README.md
```

## Future Enhancements

- User authentication and individual accounts.
- Database integration using SQLite or PostgreSQL.
- Email and deadline reminders.
- Multi-user task collaboration.
- Cloud deployment.

## Internship

Developed as part of the Cognifyz Technologies Software Development Internship.

## Author

Kanishka Sri D