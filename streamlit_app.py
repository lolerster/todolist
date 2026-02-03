"""
Streamlit frontend for the Todo List app.
Calls the FastAPI backend (main.py) via HTTP. Start the API first:
  uvicorn main:app --reload
Then run: streamlit run streamlit_app.py
"""
from datetime import date, timedelta
import httpx
import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()
API_BASE = os.getenv("FASTAPI_URL", "http://localhost:8000")


def get_due_section(due: date, today: date) -> str:
    """Return section label: Due Today, Due Tomorrow, Due This Week, Due in >1 Month."""
    if due == today:
        return "Due Today"
    if due == today + timedelta(days=1):
        return "Due Tomorrow"
    end_week = today + timedelta(days=7)
    if today < due <= end_week:
        return "Due This Week"
    return "Due in >1 Month"


def parse_date(s: str) -> date:
    """Parse ISO date string from API."""
    return date.fromisoformat(s[:10])


def load_todos() -> list[dict]:
    """GET /todos"""
    try:
        r = httpx.get(f"{API_BASE}/todos", timeout=10.0)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        st.error(f"Failed to load todos: {e}")
        return []
    except Exception as e:
        st.error(f"Error: {e}")
        return []


def create_todo(title: str, start_date: date, due_date: date) -> dict | None:
    """POST /todos"""
    if start_date > due_date:
        st.error("Start date must be before due date.")
        return None
    try:
        r = httpx.post(
            f"{API_BASE}/todos",
            json={
                "title": title,
                "start_date": start_date.isoformat(),
                "due_date": due_date.isoformat(),
            },
            timeout=10.0,
        )
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as e:
        st.error(f"Create failed: {e.response.text}")
        return None
    except httpx.HTTPError as e:
        st.error(f"Request failed: {e}")
        return None


def update_todo(
    todo_id: int,
    title: str,
    start_date: date,
    due_date: date,
    completed: bool,
) -> dict | None:
    """PUT /todos/{todo_id}"""
    if start_date > due_date:
        st.error("Start date must be before due date.")
        return None
    try:
        r = httpx.put(
            f"{API_BASE}/todos/{todo_id}",
            json={
                "title": title,
                "start_date": start_date.isoformat(),
                "due_date": due_date.isoformat(),
                "completed": completed,
            },
            timeout=10.0,
        )
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as e:
        st.error(f"Update failed: {e.response.text}")
        return None
    except httpx.HTTPError as e:
        st.error(f"Request failed: {e}")
        return None


def delete_todo(todo_id: int) -> bool:
    """DELETE /todos/{todo_id}"""
    try:
        r = httpx.delete(f"{API_BASE}/todos/{todo_id}", timeout=10.0)
        r.raise_for_status()
        return True
    except httpx.HTTPError as e:
        st.error(f"Delete failed: {e}")
        return False


def toggle_complete(item: dict) -> dict | None:
    """PUT /todos/{id} with completed flipped."""
    return update_todo(
        item["id"],
        item["title"],
        parse_date(item["start_date"]),
        parse_date(item["due_date"]),
        not item["completed"],
    )


st.set_page_config(page_title="Todo List", page_icon="✓", layout="wide")
st.title("Todo List")

today = date.today()
sections_order = ["Due Today", "Due Tomorrow", "Due This Week", "Due in >1 Month"]

# --- Add new item ---
with st.expander("Add new item", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        new_title = st.text_input("Title", key="new_title", placeholder="What to do?")
    with col2:
        new_start = st.date_input("Start date", value=today, key="new_start")
    with col3:
        new_due = st.date_input("Due date", value=today, key="new_due")
    if st.button("Add item"):
        if new_title.strip():
            if create_todo(new_title.strip(), new_start, new_due) is not None:
                st.rerun()
        else:
            st.warning("Enter a title.")

# --- Load and group by due section ---
todos = load_todos()
by_section: dict[str, list[dict]] = {s: [] for s in sections_order}
for item in todos:
    due = parse_date(item["due_date"])
    section = get_due_section(due, today)
    by_section[section].append(item)

# --- Render each section ---
for section in sections_order:
    items = by_section[section]
    if not items:
        continue
    st.subheader(section)
    for item in items:
        with st.container():
            col_check, col_title, col_edit, col_del = st.columns([1, 8, 2, 1])
            with col_check:
                current = item["completed"]
                new_checked = st.checkbox(
                    "Done",
                    value=current,
                    key=f"check_{item['id']}",
                    label_visibility="collapsed",
                )
                if new_checked != current:
                    toggle_complete(item)
                    st.rerun()
            with col_title:
                if item["completed"]:
                    st.markdown(f"~~{item['title']}~~")
                else:
                    st.write(item["title"])
            with col_edit:
                if st.button("Edit", key=f"edit_{item['id']}"):
                    st.session_state[f"editing_{item['id']}"] = True
            with col_del:
                if st.button("🗑️", key=f"del_{item['id']}", help="Delete"):
                    if delete_todo(item["id"]):
                        st.rerun()

        # Inline edit form
        if st.session_state.get(f"editing_{item['id']}", False):
            with st.form(key=f"form_edit_{item['id']}"):
                edit_title = st.text_input("Title", value=item["title"], key=f"title_{item['id']}")
                edit_start = st.date_input(
                    "Start date",
                    value=parse_date(item["start_date"]),
                    key=f"start_{item['id']}",
                )
                edit_due = st.date_input(
                    "Due date",
                    value=parse_date(item["due_date"]),
                    key=f"due_{item['id']}",
                )
                edit_completed = st.checkbox(
                    "Completed",
                    value=item["completed"],
                    key=f"completed_{item['id']}",
                )
                sub_col1, sub_col2, _ = st.columns([1, 1, 2])
                with sub_col1:
                    if st.form_submit_button("Save"):
                        if update_todo(
                            item["id"],
                            edit_title,
                            edit_start,
                            edit_due,
                            edit_completed,
                        ) is not None:
                            st.session_state[f"editing_{item['id']}"] = False
                            st.rerun()
                with sub_col2:
                    if st.form_submit_button("Cancel"):
                        st.session_state[f"editing_{item['id']}"] = False
                        st.rerun()
    st.divider()
