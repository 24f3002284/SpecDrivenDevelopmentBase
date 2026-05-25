# Kanban Task Tracker

A beautiful, modern, responsive Kanban Task Tracker web application built using Python Flask, Jinja2 templates, and SQLite.

## Layout

```
app/
├── __init__.py
├── db.py            # SQLite database schema, initialization, and queries
├── main.py          # Flask application entrypoint & routing
├── static/
│   ├── css/
│   │   └── style.css # Premium, responsive CSS with Dark Mode
│   └── js/
│       └── app.js   # Drag-and-drop & theme toggle vanilla Javascript
└── templates/
    ├── base.html    # Shared header/footer layout
    ├── board.html   # Column-based Kanban board
    └── list.html    # TODO structured list view
```

## Features

- **Kanban Board View**: Column-based structure (*To Do*, *In Progress*, *Done*).
- **Interactive Drag and Drop**: Seamlessly move tasks between columns with AJAX updates (Vanilla JS).
- **TODO List View**: Structured list of all tasks with filtering, search, and due date sorting.
- **Premium Aesthetics**: Harmonious custom colors, responsive grid layout, subtle hover transitions, glassmorphic elements, and full Dark Mode support.
- **SQLite Persistence**: Tasks are persisted locally in a SQLite database (`tasks.db`).
- **Seed Tasks**: Automatically seeds sample tasks on the first run for an interactive experience.

## Setup

1. Create a Python virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -e .
   ```

3. Run the application:
   ```bash
   flask --app app.main run --port 8000
   ```

4. Open [http://localhost:8000](http://localhost:8000) in your browser.
