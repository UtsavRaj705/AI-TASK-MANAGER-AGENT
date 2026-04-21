import streamlit as st
from agent import run_agent
from storage import load_tasks, save_tasks
from datetime import datetime

st.set_page_config(
    page_title="AI Task Manager",
    page_icon="✅",
    layout="wide"
)

st.markdown("""
<style>
    .priority-high   { color: #E24B4A; font-weight: 600; }
    .priority-medium { color: #EF9F27; font-weight: 600; }
    .priority-low    { color: #639922; font-weight: 600; }
    .status-completed   { color: #1D9E75; }
    .status-in_progress { color: #378ADD; }
    .status-pending     { color: #888780; }
    .task-card {
        background: #f9f9f9;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        border-left: 4px solid #ddd;
    }
</style>
""", unsafe_allow_html=True)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "messages_display" not in st.session_state:
    st.session_state.messages_display = []

col1, col2 = st.columns([1.1, 0.9], gap="large")

with col1:
    st.title("🤖 AI Task Manager & Planner")
    st.caption("Powered by OpenAI GPT-4o-mini — Tell me your goal and I'll break it into tasks!")

    for msg in st.session_state.messages_display:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("E.g. I want to prepare for a job interview in 7 days")

    if user_input:
        st.session_state.messages_display.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = run_agent(user_input, st.session_state.chat_history)
            st.markdown(reply)

        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.session_state.messages_display.append({"role": "assistant", "content": reply})
        st.rerun()

with col2:
    st.subheader("📋 Task Board")

    tasks = load_tasks()

    if not tasks:
        st.info("No tasks yet. Ask the AI to plan a goal for you!")
    else:
        total = len(tasks)
        done = sum(1 for t in tasks if t["status"] == "completed")
        pct = int(done / total * 100)

        st.progress(pct / 100, text=f"{done}/{total} tasks completed ({pct}%)")
        st.markdown("---")

        priority_order = {"high": 0, "medium": 1, "low": 2}
        tasks_sorted = sorted(tasks, key=lambda t: priority_order.get(t["priority"], 2))

        goals = {}
        for t in tasks_sorted:
            g = t.get("parent_goal", "General")
            goals.setdefault(g, []).append(t)

        for goal, goal_tasks in goals.items():
            with st.expander(f"🎯 {goal}", expanded=True):
                for t in goal_tasks:
                    priority_color = {"high": "#E24B4A", "medium": "#EF9F27", "low": "#639922"}.get(t["priority"], "#888")
                    status_icon = {"completed": "✅", "in_progress": "🔄", "pending": "⏳"}.get(t["status"], "⏳")

                    with st.container():
                        c1, c2 = st.columns([3, 1])
                        with c1:
                            st.markdown(f"**{status_icon} {t['title']}**")
                            st.caption(t["description"])
                            st.markdown(
                                f"<span style='color:{priority_color};font-size:12px;'>● {t['priority'].upper()}</span>"
                                f"&nbsp;&nbsp;<span style='color:#888;font-size:12px;'>📅 {t['deadline']}</span>"
                                f"&nbsp;&nbsp;<span style='color:#888;font-size:12px;'>ID: {t['id']}</span>",
                                unsafe_allow_html=True
                            )
                        with c2:
                            new_status = st.selectbox(
                                "Status",
                                ["pending", "in_progress", "completed"],
                                index=["pending", "in_progress", "completed"].index(t["status"]),
                                key=f"status_{t['id']}",
                                label_visibility="collapsed"
                            )
                            if new_status != t["status"]:
                                t["status"] = new_status
                                save_tasks(tasks)
                                st.rerun()
                        st.markdown("---")

    if tasks:
        if st.button("🗑️ Clear all tasks", type="secondary"):
            save_tasks([])
            st.rerun()
