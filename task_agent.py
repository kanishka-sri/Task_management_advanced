
import os
import streamlit as st

from dotenv import load_dotenv
from google import genai

from google.genai import types

from task_tools import (
    get_all_tasks,
    get_pending_tasks,
    get_overdue_tasks,
    create_new_task,
    complete_task,
    remove_task
)


load_dotenv()


def get_api_key():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Add GEMINI_API_KEY to your .env file "
            "or Streamlit Secrets."
        )

    return api_key


client = genai.Client(api_key=get_api_key())


def create_task_agent(previous_messages=None):

    history = []

    if previous_messages:

        for message in previous_messages:

            role = (
                "user"
                if message["role"] == "user"
                else "model"
            )

            history.append(
                types.Content(
                    role=role,
                    parts=[
                        types.Part.from_text(
                            text=message["content"]
                        )
                    ]
                )
            )

    chat = client.chats.create(

        model="gemini-3.5-flash-lite",

        history=history,

        config={

            "system_instruction": """
You are TaskFlow AI Assistant.

You help users manage their tasks and improve productivity.

AVAILABLE TOOLS:

1. get_all_tasks
   View all tasks.

2. get_pending_tasks
   View incomplete tasks.

3. get_overdue_tasks
   Find overdue tasks.

4. create_new_task
   Create a new task.

5. complete_task
   Mark a task as completed.

6. remove_task
   Delete a task.

RULES:

- Use task tools whenever the user asks about actual task data.
- Never invent task information.
- Use task IDs when completing or deleting tasks.
- Before deleting a task, ask for confirmation.
- Before completing a task, confirm which task the user means
  if the ID or task identity is unclear.
- Before creating a task, ask for missing essential information.
- Do not claim an action succeeded unless the tool confirms it.
- Give friendly, clear and concise answers.
- Help users prioritize their workload.
- Never reveal API keys or secrets.
""",

            "tools": [
                get_all_tasks,
                get_pending_tasks,
                get_overdue_tasks,
                create_new_task,
                complete_task,
                remove_task
            ]
        }
    )

    return chat


def run_task_agent(user_message, chat_session):

    try:

        response = chat_session.send_message(user_message)

        return response.text or "No response generated."

    except Exception as error:

        return f"AI Assistant Error: {error}"
