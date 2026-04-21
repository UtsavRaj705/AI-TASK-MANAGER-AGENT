import json
import os
from openai import OpenAI
from datetime import datetime
from storage import load_tasks, save_tasks, generate_id

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the task list",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task title"},
                    "description": {"type": "string", "description": "Task details"},
                    "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                    "deadline": {"type": "string", "description": "Deadline in YYYY-MM-DD format"},
                    "parent_goal": {"type": "string", "description": "The main goal this task belongs to"}
                },
                "required": ["title", "description", "priority", "deadline", "parent_goal"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List all current tasks",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task_status",
            "description": "Update the status of a task",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["pending", "in_progress", "completed"]}
                },
                "required": ["task_id", "status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task by ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "string"}
                },
                "required": ["task_id"]
            }
        }
    }
]


def handle_tool_call(name, args):
    tasks = load_tasks()

    if name == "add_task":
        task = {
            "id": generate_id(),
            "title": args["title"],
            "description": args["description"],
            "priority": args["priority"],
            "deadline": args["deadline"],
            "parent_goal": args["parent_goal"],
            "status": "pending",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        tasks.append(task)
        save_tasks(tasks)
        return f"Task '{task['title']}' added with ID {task['id']}."

    elif name == "list_tasks":
        if not tasks:
            return "No tasks found."
        return json.dumps(tasks, indent=2)

    elif name == "update_task_status":
        for t in tasks:
            if t["id"] == args["task_id"]:
                t["status"] = args["status"]
                save_tasks(tasks)
                return f"Task '{t['title']}' updated to '{args['status']}'."
        return f"Task ID {args['task_id']} not found."

    elif name == "delete_task":
        before = len(tasks)
        tasks = [t for t in tasks if t["id"] != args["task_id"]]
        save_tasks(tasks)
        return "Task deleted." if len(tasks) < before else "Task not found."

    return "Unknown tool."


def run_agent(user_message: str, chat_history: list) -> str:
    system_prompt = (
        "You are an AI Task Manager & Planner Agent. "
        "When a user gives you a goal, break it into clear actionable sub-tasks with priorities and realistic deadlines. "
        "Use the provided tools to add, list, update, or delete tasks. "
        "Always be concise and helpful. Today's date is " + datetime.now().strftime("%Y-%m-%d") + "."
    )

    messages = [{"role": "system", "content": system_prompt}]
    for h in chat_history:
        messages.append(h)
    messages.append({"role": "user", "content": user_message})

    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )
        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                result = handle_tool_call(tc.function.name, args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result
                })
        else:
            return msg.content
