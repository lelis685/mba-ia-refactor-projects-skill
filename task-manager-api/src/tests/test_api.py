import unittest
import json
from app import app, db
from models.user import User
from models.category import Category
from models.task import Task
from datetime import datetime, timedelta

class TaskManagerAPITestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = app.test_client()

        with app.app_context():
            db.create_all()

            # Create basic users and categories for tests
            u1 = User(name='Test User 1', email='test1@test.com', role='user')
            u1.set_password('password123')
            u1.save()
            self.u1_id = u1.id

            c1 = Category(name='Work', description='Work tasks', color='#000000')
            c1.save()
            self.c1_id = c1.id

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_health_check(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'ok')

    def test_index(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Task Manager API')

    def test_user_creation_and_login(self):
        # Create a new user
        user_data = {
            'name': 'New User',
            'email': 'newuser@test.com',
            'password': 'password123',
            'role': 'user'
        }
        response = self.client.post('/users', json=user_data)
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'New User')
        self.assertEqual(data['email'], 'newuser@test.com')

        # Test login
        login_data = {
            'email': 'newuser@test.com',
            'password': 'password123'
        }
        response = self.client.post('/login', json=login_data)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)
        self.assertEqual(data['user']['name'], 'New User')

    def test_user_creation_validation(self):
        # Password too short
        user_data = {
            'name': 'New User',
            'email': 'newuser@test.com',
            'password': '123',
            'role': 'user'
        }
        response = self.client.post('/users', json=user_data)
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Senha deve ter no mínimo 4 caracteres')

    def test_task_creation_and_lifecycle(self):
        # Create a task
        task_data = {
            'title': 'Finish Refactoring',
            'description': 'Migrate task manager to MVC',
            'status': 'pending',
            'priority': 1,
            'user_id': self.u1_id,
            'category_id': self.c1_id,
            'due_date': '2026-12-31',
            'tags': ['refactor', 'mvc']
        }
        response = self.client.post('/tasks', json=task_data)
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        task_id = data['id']
        self.assertEqual(data['title'], 'Finish Refactoring')
        self.assertEqual(data['status'], 'pending')
        self.assertEqual(data['overdue'], False)

        # Retrieve the task
        response = self.client.get(f'/tasks/{task_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Finish Refactoring')

        # Update the task
        update_data = {
            'status': 'in_progress',
            'priority': 2
        }
        response = self.client.put(f'/tasks/{task_id}', json=update_data)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'in_progress')
        self.assertEqual(data['priority'], 2)

        # Delete the task
        response = self.client.delete(f'/tasks/{task_id}')
        self.assertEqual(response.status_code, 200)

        # Try to retrieve deleted task
        response = self.client.get(f'/tasks/{task_id}')
        self.assertEqual(response.status_code, 404)

    def test_category_crud(self):
        # Create category
        cat_data = {
            'name': 'Personal',
            'description': 'Personal stuff',
            'color': '#ff0000'
        }
        response = self.client.post('/categories', json=cat_data)
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        cat_id = data['id']

        # Get categories
        response = self.client.get('/categories')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(len(data) >= 2)

        # Update category
        update_data = {
            'name': 'Home',
            'color': '#00ff00'
        }
        response = self.client.put(f'/categories/{cat_id}', json=update_data)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Home')
        self.assertEqual(data['color'], '#00ff00')

        # Delete category
        response = self.client.delete(f'/categories/{cat_id}')
        self.assertEqual(response.status_code, 200)

    def test_reports(self):
        # Add some tasks with different statuses and priorities
        with app.app_context():
            t1 = Task(title='Task 1', status='done', priority=1, user_id=self.u1_id, category_id=self.c1_id)
            t2 = Task(title='Task 2', status='pending', priority=2, user_id=self.u1_id, category_id=self.c1_id)
            t3 = Task(title='Task 3', status='cancelled', priority=3, user_id=self.u1_id, category_id=self.c1_id)
            t4 = Task(title='Task 4', status='pending', priority=1, user_id=self.u1_id, category_id=self.c1_id, due_date=datetime.utcnow() - timedelta(days=5))
            db.session.add_all([t1, t2, t3, t4])
            db.session.commit()

        # Get summary report
        response = self.client.get('/reports/summary')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['overview']['total_tasks'], 4)
        self.assertEqual(data['tasks_by_status']['done'], 1)
        self.assertEqual(data['tasks_by_status']['pending'], 2)
        self.assertEqual(data['tasks_by_status']['cancelled'], 1)
        self.assertEqual(data['overdue']['count'], 1)

        # Get user specific report
        response = self.client.get(f'/reports/user/{self.u1_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['statistics']['total_tasks'], 4)
        self.assertEqual(data['statistics']['done'], 1)
        self.assertEqual(data['statistics']['overdue'], 1)

if __name__ == '__main__':
    unittest.main()
