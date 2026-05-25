import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DATABASE_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'tasks.db')

@contextmanager
def get_db():
    """Context manager that yields a database connection, committing on success, rolling back on error, and closing the connection at the end."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    """Create database tables and seed initial data if empty."""
    schema = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'todo', -- 'todo', 'inprogress', 'done'
        priority TEXT NOT NULL DEFAULT 'medium', -- 'low', 'medium', 'high'
        due_date TEXT, -- YYYY-MM-DD
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        completed_at TEXT
    );
    """
    
    with get_db() as conn:
        conn.execute(schema)
        
        # Check if we should seed default tasks
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM tasks")
        count = cursor.fetchone()[0]
        
        if count == 0:
            seed_tasks = [
                (
                    "Welcome to Kanban Task Tracker!",
                    "This is a sample task in the 'To Do' column. You can drag and drop it into another column to change its status, or click Edit to view and modify details.",
                    "todo",
                    "low",
                    datetime.now().strftime("%Y-%m-%d")
                ),
                (
                    "Implement Flask Backend",
                    "Build routing, SQLite database access helpers, and error handling in app/main.py and app/db.py.",
                    "inprogress",
                    "high",
                    datetime.now().strftime("%Y-%m-%d")
                ),
                (
                    "Create Premium Design CSS Layout",
                    "Design custom responsive grid, HSL-tailored colors, Dark Mode toggle, glassmorphic UI components, and card drag/hover micro-animations.",
                    "inprogress",
                    "medium",
                    datetime.now().strftime("%Y-%m-%d")
                ),
                (
                    "Define Project Requirements",
                    "Establish tech stack parameters, no-JS-build constraints, and essential features list.",
                    "done",
                    "low",
                    datetime.now().strftime("%Y-%m-%d")
                )
            ]
            
            cursor.executemany(
                """
                INSERT INTO tasks (title, description, status, priority, due_date, completed_at)
                VALUES (?, ?, ?, ?, ?, CASE WHEN ? = 'done' THEN CURRENT_TIMESTAMP ELSE NULL END)
                """,
                [(t[0], t[1], t[2], t[3], t[4], t[2]) for t in seed_tasks]
            )

def get_all_tasks(status=None, search_query=None, sort_by=None, priority=None):
    """Retrieve all tasks based on optional status, search query, priority, and sorting."""
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    
    if status:
        query += " AND status = ?"
        params.append(status)
        
    if priority:
        query += " AND priority = ?"
        params.append(priority)
        
    if search_query:
        query += " AND (title LIKE ? OR description LIKE ?)"
        params.append(f"%{search_query}%")
        params.append(f"%{search_query}%")
        
    if sort_by == 'due_date':
        # Tasks without due dates go to the end
        query += " ORDER BY CASE WHEN due_date IS NULL OR due_date = '' THEN 1 ELSE 0 END, due_date ASC"
    elif sort_by == 'priority':
        query += " ORDER BY CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 WHEN 'low' THEN 3 ELSE 4 END"
    elif sort_by == 'created_at':
        query += " ORDER BY created_at DESC"
    else:
        # Default sort: created_at ascending
        query += " ORDER BY created_at ASC"
        
    with get_db() as conn:
        return conn.execute(query, params).fetchall()

def get_task_by_id(task_id):
    """Retrieve a single task by ID."""
    with get_db() as conn:
        return conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

def create_task(title, description, status='todo', priority='medium', due_date=None):
    """Insert a new task."""
    completed_at = datetime.now().isoformat() if status == 'done' else None
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title, description, status, priority, due_date, completed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, description, status, priority, due_date, completed_at)
        )
        return cursor.lastrowid

def update_task(task_id, title, description, status, priority, due_date):
    """Update a task's fields and handle completion timestamp adjustment."""
    task = get_task_by_id(task_id)
    if not task:
        return False
        
    completed_at = task['completed_at']
    if status == 'done' and task['status'] != 'done':
        completed_at = datetime.now().isoformat()
    elif status != 'done':
        completed_at = None
        
    with get_db() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, status = ?, priority = ?, due_date = ?, completed_at = ?
            WHERE id = ?
            """,
            (title, description, status, priority, due_date, completed_at, task_id)
        )
        return True

def update_task_status(task_id, status):
    """Specifically update a task's status (often from drag-and-drop actions)."""
    task = get_task_by_id(task_id)
    if not task:
        return False
        
    completed_at = task['completed_at']
    if status == 'done' and task['status'] != 'done':
        completed_at = datetime.now().isoformat()
    elif status != 'done':
        completed_at = None
        
    with get_db() as conn:
        conn.execute(
            "UPDATE tasks SET status = ?, completed_at = ? WHERE id = ?",
            (status, completed_at, task_id)
        )
        return True

def complete_task(task_id):
    """Mark a task status as 'done' and record timestamp."""
    completed_at = datetime.now().isoformat()
    with get_db() as conn:
        conn.execute(
            "UPDATE tasks SET status = 'done', completed_at = ? WHERE id = ?",
            (completed_at, task_id)
        )
        return True

def delete_task(task_id):
    """Remove a task."""
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return True
