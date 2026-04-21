# AI Task Manager & Planner Agent

An Agentic AI application that breaks down your goals into actionable sub-tasks using OpenAI GPT-4o-mini with tool calling.

## Features
- Natural language goal input — describe any goal and the agent plans it
- AI breaks goals into prioritized sub-tasks with deadlines
- Task board with status tracking (pending / in progress / completed)
- Progress bar per goal
- JSON-based persistent local storage
- Streamlit web UI

## Tech Stack
- Python 3.10+
- OpenAI API (GPT-4o-mini) with function/tool calling
- Streamlit (UI)
- JSON file storage

## Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd ai_task_manager
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set your OpenAI API key:
```bash
cp .env.example .env
# Edit .env and add your key
```

4. Run the app:
```bash
streamlit run app.py
```

## Usage
- Type a goal like "I want to build a portfolio website in 2 weeks"
- The agent will break it into sub-tasks with priorities and deadlines
- Track progress on the right-hand task board
- Update task status using the dropdowns
