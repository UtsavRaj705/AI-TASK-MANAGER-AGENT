import json
import os
import uuid

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "tasks.json")


def load_tasks() -> list:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_tasks(tasks: list):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def generate_id() -> str:
    return str(uuid.uuid4())[:8]
