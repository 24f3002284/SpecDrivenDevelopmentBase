import os
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from app.db import (
    init_db,
    get_all_tasks,
    get_task_by_id,
    create_task,
    update_task,
    update_task_status,
    complete_task,
    delete_task,
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'kanban-task-tracker-secret-dev')

# Initialize SQLite database schema and seed tasks on startup
with app.app_context():
    init_db()

@app.context_processor
def inject_now():
    from datetime import datetime
    return {'current_date': datetime.now().strftime('%Y-%m-%d')}

@app.route('/')
def index():
    """Redirect home to board view."""
    return redirect(url_for('board'))

@app.route('/board')
def board():
    """Render Kanban board view."""
    tasks = get_all_tasks()
    
    # Group tasks by column status
    todo_tasks = [t for t in tasks if t['status'] == 'todo']
    inprogress_tasks = [t for t in tasks if t['status'] == 'inprogress']
    done_tasks = [t for t in tasks if t['status'] == 'done']
    
    return render_template(
        'board.html',
        todo_tasks=todo_tasks,
        inprogress_tasks=inprogress_tasks,
        done_tasks=done_tasks
    )

@app.route('/list')
def list_view():
    """Render TODO list view with filtering and sorting."""
    search_query = request.args.get('q', '').strip()
    priority_filter = request.args.get('priority', '').strip()
    sort_by = request.args.get('sort', 'created_at').strip()
    
    # If priority filter is 'all', treat it as empty
    priority = priority_filter if priority_filter in ['low', 'medium', 'high'] else None
    
    tasks = get_all_tasks(
        search_query=search_query,
        priority=priority,
        sort_by=sort_by
    )
    
    return render_template(
        'list.html',
        tasks=tasks,
        search_query=search_query,
        priority_filter=priority_filter,
        sort_by=sort_by
    )

@app.route('/tasks', methods=['POST'])
def add_task():
    """Create a new task."""
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'todo').strip()
    priority = request.form.get('priority', 'medium').strip()
    due_date = request.form.get('due_date', '').strip()
    
    if not title:
        flash('Task title is required!', 'error')
        return redirect(request.referrer or url_for('board'))
        
    if status not in ['todo', 'inprogress', 'done']:
        status = 'todo'
    if priority not in ['low', 'medium', 'high']:
        priority = 'medium'
    if not due_date:
        due_date = None
        
    try:
        create_task(
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date
        )
        flash('Task added successfully!', 'success')
    except Exception as e:
        flash(f'Error creating task: {str(e)}', 'error')
        
    return redirect(request.referrer or url_for('board'))

@app.route('/tasks/<int:task_id>/edit', methods=['POST'])
def edit_task(task_id):
    """Edit details of a task."""
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'todo').strip()
    priority = request.form.get('priority', 'medium').strip()
    due_date = request.form.get('due_date', '').strip()
    
    if not title:
        flash('Task title is required!', 'error')
        return redirect(request.referrer or url_for('board'))
        
    if status not in ['todo', 'inprogress', 'done']:
        status = 'todo'
    if priority not in ['low', 'medium', 'high']:
        priority = 'medium'
    if not due_date:
        due_date = None
        
    try:
        updated = update_task(
            task_id=task_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date
        )
        if updated:
            flash('Task updated successfully!', 'success')
        else:
            flash('Task not found!', 'error')
    except Exception as e:
        flash(f'Error updating task: {str(e)}', 'error')
        
    return redirect(request.referrer or url_for('board'))

@app.route('/tasks/<int:task_id>/update-status', methods=['POST'])
def update_status(task_id):
    """AJAX-ready status update route."""
    # Check if request content is JSON
    if request.is_json:
        data = request.get_json()
        status = data.get('status', '').strip()
    else:
        status = request.form.get('status', '').strip()
        
    if status not in ['todo', 'inprogress', 'done']:
        return jsonify({'success': False, 'message': 'Invalid status'}), 400
        
    try:
        updated = update_task_status(task_id, status)
        if updated:
            return jsonify({
                'success': True,
                'message': 'Status updated successfully',
                'task_id': task_id,
                'status': status
            })
        else:
            return jsonify({'success': False, 'message': 'Task not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/tasks/<int:task_id>/complete', methods=['POST'])
def complete(task_id):
    """Quick mark task as completed (Done)."""
    try:
        updated = complete_task(task_id)
        if updated:
            flash('Task marked as completed!', 'success')
        else:
            flash('Task not found!', 'error')
    except Exception as e:
        flash(f'Error completing task: {str(e)}', 'error')
        
    return redirect(request.referrer or url_for('board'))

@app.route('/tasks/<int:task_id>/delete', methods=['POST'])
def delete(task_id):
    """Delete a task."""
    try:
        deleted = delete_task(task_id)
        if deleted:
            flash('Task deleted successfully!', 'success')
        else:
            flash('Task not found!', 'error')
    except Exception as e:
        flash(f'Error deleting task: {str(e)}', 'error')
        
    return redirect(request.referrer or url_for('board'))

if __name__ == '__main__':
    app.run(debug=True, port=8000)
