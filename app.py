
import streamlit as st
import pandas as pd
import json

from datetime import date

from task_service import (
    load_tasks,
    save_tasks,
    add_task,
    delete_task,
    toggle_task
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="TaskFlow | Advanced Task Manager",
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0e1117;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #151b29;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #ffffff;
}

.subtitle {
    color: #94a3b8;
    font-size: 15px;
}

.metric-card {
    background: #1b2434;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #293449;
}

.metric-label {
    color: #94a3b8;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: bold;
}

.task-card {
    background: #1b2434;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #293449;
    margin-bottom: 12px;
}

section[data-testid="stForm"] {
    background-color: #151b29;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #293449;
}

.stButton button {
    border-radius: 8px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()


def refresh_tasks():
    st.session_state.tasks = load_tasks()


def save_current_tasks():
    save_tasks(st.session_state.tasks)


def is_overdue(task):

    if task.get("completed", False):
        return False

    due_date = task.get("due_date", "")

    if not due_date:
        return False

    try:
        return date.fromisoformat(due_date) < date.today()

    except (ValueError, TypeError):
        return False


def format_date(value):

    if not value:
        return "Not set"

    try:
        return date.fromisoformat(value).strftime("%d %b %Y")

    except (ValueError, TypeError):
        return str(value)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("# ✅ TaskFlow")

    st.caption("Advanced Task Management System")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Add Task",
            "Manage Tasks",
            "Analytics",
            "AI Assistant"
        ]
    )

    st.divider()

    st.markdown("### 📌 Project Information")

    st.caption("Cognifyz Technologies Internship")
    st.caption("Python + Streamlit + JSON + Gemini AI")

    st.divider()

    if st.button("🔄 Refresh Tasks", use_container_width=True):

        refresh_tasks()
        st.rerun()


# --------------------------------------------------
# COMMON TASK STATISTICS
# --------------------------------------------------

tasks = st.session_state.tasks

total_tasks = len(tasks)

completed_tasks = sum(
    1 for task in tasks
    if task.get("completed", False)
)

pending_tasks = total_tasks - completed_tasks

overdue_tasks = sum(
    1 for task in tasks
    if is_overdue(task)
)

high_priority_tasks = sum(
    1 for task in tasks
    if task.get("priority") == "High"
    and not task.get("completed", False)
)

completion_rate = (
    completed_tasks / total_tasks * 100
    if total_tasks > 0 else 0
)


# ==================================================
# PAGE 1: DASHBOARD
# ==================================================

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Welcome to your personal task management workspace.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "Total Tasks", total_tasks),
        (col2, "Completed", completed_tasks),
        (col3, "Pending", pending_tasks),
        (col4, "Overdue", overdue_tasks)
    ]

    for column, label, value in metrics:

        with column:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    st.subheader("📈 Overall Progress")

    st.progress(completion_rate / 100)

    st.caption(
        f"{completion_rate:.1f}% of all tasks completed"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("🔥 Priority Overview")

        for priority in ["High", "Medium", "Low"]:

            count = sum(
                1 for task in tasks
                if task.get("priority", "Medium") == priority
                and not task.get("completed", False)
            )

            st.write(f"**{priority} Priority:** {count}")

    with right:

        st.subheader("⚠️ Important Reminders")

        st.metric("Overdue Tasks", overdue_tasks)

        st.metric(
            "High Priority Pending",
            high_priority_tasks
        )

    st.divider()

    st.subheader("📝 Recent Tasks")

    if tasks:

        recent_tasks = sorted(
            tasks,
            key=lambda task: task.get("created_at", ""),
            reverse=True
        )[:5]

        for task in recent_tasks:

            status = (
                "✅ Completed"
                if task.get("completed", False)
                else "⏳ Pending"
            )

            st.markdown(f"""
            <div class="task-card">
                <b>{task.get("title", "Untitled")}</b><br>
                <span style="color:#94a3b8;">
                    {task.get("category", "General")} |
                    {task.get("priority", "Medium")} Priority |
                    {status}
                </span>
            </div>
            """, unsafe_allow_html=True)

    else:

        st.info(
            "No tasks available. Start by adding your first task!"
        )


# ==================================================
# PAGE 2: ADD TASK
# ==================================================

elif page == "Add Task":

    st.title("➕ Create a New Task")

    st.caption(
        "Add a task with its description, category and deadline."
    )

    with st.form("add_task_form", clear_on_submit=True):

        title = st.text_input(
            "Task Name *",
            placeholder="Example: Complete Python OOP"
        )

        description = st.text_area(
            "Description",
            placeholder="Write a short description..."
        )

        col1, col2 = st.columns(2)

        with col1:

            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"]
            )

        with col2:

            category = st.selectbox(
                "Category",
                ["Study", "Work", "Personal", "Project", "Other"]
            )

        add_due_date = st.checkbox("Set a due date")

        due_date = None

        if add_due_date:

            due_date = st.date_input(
                "Due Date",
                min_value=date.today()
            )

        submitted = st.form_submit_button(
            "➕ Add Task",
            use_container_width=True
        )

        if submitted:

            if not title.strip():

                st.error("Please enter a task name.")

            else:

                try:

                    add_task(
                        tasks,
                        title,
                        priority,
                        due_date.isoformat() if due_date else "",
                        description,
                        category
                    )

                    st.success("Task added successfully!")

                    st.rerun()

                except (ValueError, RuntimeError) as error:

                    st.error(f"Unable to add task: {error}")


# ==================================================
# PAGE 3: MANAGE TASKS
# ==================================================

elif page == "Manage Tasks":

    st.title("📋 Manage Your Tasks")

    st.caption(
        "Search, filter, edit, complete or delete your tasks."
    )

    if not tasks:

        st.info("No tasks found. Add a task to get started.")

    else:

        search = st.text_input(
            "🔍 Search Tasks",
            placeholder="Search by task name..."
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            status_filter = st.selectbox(
                "Status",
                ["All", "Pending", "Completed"]
            )

        with col2:

            priority_filter = st.selectbox(
                "Priority",
                ["All", "High", "Medium", "Low"]
            )

        with col3:

            category_filter = st.selectbox(
                "Category",
                ["All"] + sorted(set(
                    task.get("category", "General")
                    for task in tasks
                ))
            )

        filtered_tasks = []

        for task in tasks:

            if search.lower() not in task.get("title", "").lower():
                continue

            if (
                status_filter == "Pending"
                and task.get("completed")
            ):
                continue

            if (
                status_filter == "Completed"
                and not task.get("completed")
            ):
                continue

            if (
                priority_filter != "All"
                and task.get("priority", "Medium") != priority_filter
            ):
                continue

            if (
                category_filter != "All"
                and task.get("category", "General") != category_filter
            ):
                continue

            filtered_tasks.append(task)

        st.write(
            f"**Showing {len(filtered_tasks)} task(s)**"
        )

        st.divider()

        for task in filtered_tasks:

            task_id = task["id"]

            title = task.get("title", "Untitled")

            completed = task.get("completed", False)

            status = (
                "✅ Completed"
                if completed else "⏳ Pending"
            )

            priority = task.get("priority", "Medium")

            category = task.get("category", "General")

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    if completed:
                        st.markdown(f"### ~~{title}~~")
                    else:
                        st.markdown(f"### {title}")

                    st.caption(
                        f"ID: {task_id} | {category} | "
                        f"{priority} Priority | {status}"
                    )

                    description = task.get("description", "")

                    if description:
                        st.write(description)

                    st.caption(
                        "Due date: "
                        + format_date(task.get("due_date", ""))
                    )

                    if is_overdue(task):
                        st.warning("⚠️ This task is overdue.")

                with col2:

                    if st.button(
                        "Undo" if completed else "Complete",
                        key=f"toggle_{task_id}",
                        use_container_width=True
                    ):

                        toggle_task(tasks, task_id)
                        st.rerun()

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{task_id}",
                        use_container_width=True
                    ):

                        st.session_state[
                            f"confirm_delete_{task_id}"
                        ] = True

                if st.session_state.get(
                    f"confirm_delete_{task_id}", False
                ):

                    st.warning(
                        f"Are you sure you want to delete '{title}'?"
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        if st.button(
                            "Yes, Delete",
                            key=f"yes_delete_{task_id}"
                        ):

                            delete_task(tasks, task_id)

                            st.session_state.pop(
                                f"confirm_delete_{task_id}", None
                            )

                            st.success(
                                "Task deleted successfully!"
                            )

                            st.rerun()

                    with cancel_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{task_id}"
                        ):

                            st.session_state.pop(
                                f"confirm_delete_{task_id}", None
                            )

                            st.rerun()

                with st.expander("✏️ Edit Task"):

                    with st.form(f"edit_form_{task_id}"):

                        edited_title = st.text_input(
                            "Task Name",
                            value=task.get("title", ""),
                            key=f"title_{task_id}"
                        )

                        edited_description = st.text_area(
                            "Description",
                            value=task.get("description", ""),
                            key=f"description_{task_id}"
                        )

                        priority_options = [
                            "High", "Medium", "Low"
                        ]

                        current_priority = task.get(
                            "priority", "Medium"
                        )

                        edited_priority = st.selectbox(
                            "Priority",
                            priority_options,
                            index=(
                                priority_options.index(current_priority)
                                if current_priority in priority_options
                                else 1
                            ),
                            key=f"priority_{task_id}"
                        )

                        category_options = [
                            "Study", "Work", "Personal",
                            "Project", "Other"
                        ]

                        current_category = task.get(
                            "category", "General"
                        )

                        if current_category not in category_options:
                            category_options.append(current_category)

                        edited_category = st.selectbox(
                            "Category",
                            category_options,
                            index=category_options.index(
                                current_category
                            ),
                            key=f"category_{task_id}"
                        )

                        existing_due_date = task.get("due_date", "")

                        try:

                            default_due_date = (
                                date.fromisoformat(existing_due_date)
                                if existing_due_date
                                else date.today()
                            )

                        except (ValueError, TypeError):

                            default_due_date = date.today()

                        has_due_date = st.checkbox(
                            "Set due date",
                            value=bool(existing_due_date),
                            key=f"has_due_{task_id}"
                        )

                        edited_due_date = None

                        if has_due_date:

                            edited_due_date = st.date_input(
                                "Due Date",
                                value=default_due_date,
                                key=f"due_{task_id}"
                            )

                        update_submitted = st.form_submit_button(
                            "💾 Save Changes",
                            use_container_width=True
                        )

                        if update_submitted:

                            if not edited_title.strip():

                                st.error(
                                    "Task name cannot be empty."
                                )

                            else:

                                task["title"] = edited_title.strip()

                                task["description"] = edited_description

                                task["priority"] = edited_priority

                                task["category"] = edited_category

                                task["due_date"] = (
                                    edited_due_date.isoformat()
                                    if edited_due_date else ""
                                )

                                try:

                                    save_current_tasks()

                                    st.success(
                                        "Task updated successfully!"
                                    )

                                    st.rerun()

                                except RuntimeError as error:

                                    st.error(str(error))


# ==================================================
# PAGE 4: ANALYTICS
# ==================================================

elif page == "Analytics":

    st.title("📊 Task Analytics")

    st.caption(
        "Understand your productivity through task statistics."
    )

    if not tasks:

        st.info("Add tasks to see your analytics.")

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tasks", total_tasks)

        col2.metric(
            "Completion Rate",
            f"{completion_rate:.1f}%"
        )

        col3.metric("Overdue Tasks", overdue_tasks)

        st.divider()

        st.subheader("📌 Task Status Distribution")

        status_data = pd.DataFrame({
            "Status": ["Completed", "Pending"],
            "Tasks": [completed_tasks, pending_tasks]
        })

        st.bar_chart(
            status_data.set_index("Status")
        )

        st.subheader("🔥 Priority Distribution")

        priority_data = pd.DataFrame({
            "Priority": ["High", "Medium", "Low"],
            "Tasks": [
                sum(
                    1 for t in tasks
                    if t.get("priority") == "High"
                ),
                sum(
                    1 for t in tasks
                    if t.get("priority") == "Medium"
                ),
                sum(
                    1 for t in tasks
                    if t.get("priority") == "Low"
                )
            ]
        })

        st.bar_chart(
            priority_data.set_index("Priority")
        )

        st.subheader("📂 Tasks by Category")

        category_counts = {}

        for task in tasks:

            category = task.get("category", "General")

            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

        category_data = pd.DataFrame(
            list(category_counts.items()),
            columns=["Category", "Tasks"]
        )

        st.bar_chart(
            category_data.set_index("Category")
        )


# ==================================================
# PAGE 5: AI ASSISTANT
# ==================================================

elif page == "AI Assistant":

    st.title("🤖 TaskFlow AI Assistant")

    st.caption(
        "Your personal AI assistant for smarter task management."
    )

    from task_agent import (
        create_task_agent,
        run_task_agent
    )

    # Initialize conversation history

    if "ai_messages" not in st.session_state:

        st.session_state.ai_messages = []

    # Initialize Gemini chat session

    if "ai_chat_session" not in st.session_state:

        try:

            st.session_state.ai_chat_session = (
                create_task_agent()
            )

        except Exception as error:

            st.error(
                f"Unable to initialize AI Assistant: {error}"
            )

            st.stop()

    st.markdown("### 💬 Chat with TaskFlow AI")

    st.caption(
        "Ask about pending tasks, deadlines and productivity."
    )

    # Welcome message

    if not st.session_state.ai_messages:

        st.info(
            "Hello! I'm your TaskFlow AI Assistant. "
            "I can help you understand and organize your tasks."
        )

    # Display chat history

    for message in st.session_state.ai_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # User input

    user_input = st.chat_input(
        "Ask TaskFlow AI something..."
    )

    if user_input:

        st.session_state.ai_messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):

            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("TaskFlow AI is thinking..."):

                answer = run_task_agent(
                    user_input,
                    st.session_state.ai_chat_session
                )

                st.markdown(answer)

        st.session_state.ai_messages.append({
            "role": "assistant",
            "content": answer
        })

    st.divider()

    if st.button("🗑️ Clear Chat"):

        try:

            st.session_state.ai_messages = []

            st.session_state.ai_chat_session = (
                create_task_agent()
            )

            st.rerun()

        except Exception as error:

            st.error(f"Unable to reset chat: {error}")


# ==================================================
# EXPORT SECTION
# ==================================================

st.sidebar.divider()

st.sidebar.markdown("### 📥 Export Data")

if st.session_state.tasks:

    export_df = pd.DataFrame(
        st.session_state.tasks
    )

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8")

    json_data = json.dumps(
        st.session_state.tasks,
        indent=4
    ).encode("utf-8")

    st.sidebar.download_button(
        "⬇️ Download CSV",
        data=csv_data,
        file_name="tasks_backup.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.sidebar.download_button(
        "⬇️ Download JSON",
        data=json_data,
        file_name="tasks_backup.json",
        mime="application/json",
        use_container_width=True
    )

else:

    st.sidebar.caption(
        "Add tasks to enable exports."
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    "<center style='color:#64748b;'>"
    "TaskFlow | Advanced Task Management System"
    "<br>Built with Python, Streamlit, JSON and Gemini AI"
    "</center>",
    unsafe_allow_html=True
)
