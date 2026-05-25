import unittest
import os
import tempfile
import json
from datetime import datetime

# Adjust path to find app
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app
import app.db as db

class KanbanTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        
        # Create a temp database file
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        db.DATABASE_PATH = self.db_path
        
        # Initialize test database
        db.init_db()
        self.client = app.test_client()

    def tearDown(self):
        # Close database file descriptor and delete temp file
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def test_index_redirect(self):
        """Test home route redirects to board view."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/board'))

    def test_board_view(self):
        """Test Kanban board view loads correctly."""
        response = self.client.get('/board')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Project Board', response.data)
        # Should contain seeded tasks
        self.assertIn(b'Welcome to Kanban Task Tracker!', response.data)
        self.assertIn(b'Implement Flask Backend', response.data)

    def test_list_view(self):
        """Test TODO list view loads correctly."""
        response = self.client.get('/list')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'TODO List View', response.data)

    def test_create_task(self):
        """Test creating a new task."""
        data = {
            'title': 'Test New Task',
            'description': 'Description for testing',
            'status': 'todo',
            'priority': 'high',
            'due_date': '2026-06-01'
        }
        response = self.client.post('/tasks', data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify it exists in DB
        tasks = db.get_all_tasks()
        titles = [t['title'] for t in tasks]
        self.assertIn('Test New Task', titles)

    def test_edit_task(self):
        """Test editing a task."""
        # First find one seeded task id
        tasks = db.get_all_tasks()
        task_id = tasks[0]['id']
        
        edit_data = {
            'title': 'Modified Task Title',
            'description': 'Modified Description',
            'status': 'inprogress',
            'priority': 'high',
            'due_date': '2026-06-15'
        }
        response = self.client.post(f'/tasks/{task_id}/edit', data=edit_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Verify it changed
        task = db.get_task_by_id(task_id)
        self.assertEqual(task['title'], 'Modified Task Title')
        self.assertEqual(task['status'], 'inprogress')
        self.assertEqual(task['priority'], 'high')

    def test_update_status_ajax(self):
        """Test update status endpoint (used by drag and drop)."""
        tasks = db.get_all_tasks()
        task_id = tasks[0]['id']
        
        # Update status to done
        response = self.client.post(
            f'/tasks/{task_id}/update-status',
            data=json.dumps({'status': 'done'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        
        # Verify it updated in database
        task = db.get_task_by_id(task_id)
        self.assertEqual(task['status'], 'done')
        self.assertIsNotNone(task['completed_at'])

    def test_complete_task(self):
        """Test quick-complete action."""
        tasks = db.get_all_tasks()
        # Find one todo task
        todo_task = [t for t in tasks if t['status'] == 'todo'][0]
        
        response = self.client.post(f'/tasks/{todo_task["id"]}/complete', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Check status
        task = db.get_task_by_id(todo_task['id'])
        self.assertEqual(task['status'], 'done')
        self.assertIsNotNone(task['completed_at'])

    def test_delete_task(self):
        """Test deleting a task."""
        tasks = db.get_all_tasks()
        task_id = tasks[0]['id']
        
        response = self.client.post(f'/tasks/{task_id}/delete', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        
        # Should no longer exist
        task = db.get_task_by_id(task_id)
        self.assertIsNone(task)

if __name__ == '__main__':
    unittest.main()
