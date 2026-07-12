from database import db
from models.task import Task
from models.user import User
from models.category import Category
from datetime import datetime

class TaskController:
    @staticmethod
    def get_all_tasks():
        # Solução para o N+1 queries utilizando joinedload
        tasks = Task.query.options(db.joinedload(Task.user), db.joinedload(Task.category)).all()
        result = []
        for t in tasks:
            task_data = t.to_dict()
            task_data['overdue'] = t.is_overdue()
            task_data['user_name'] = t.user.name if t.user else None
            task_data['category_name'] = t.category.name if t.category else None
            result.append(task_data)
        return result

    @staticmethod
    def get_task_by_id(task_id):
        task = Task.query.get(task_id)
        if not task:
            return None, 'Task não encontrada'
        
        data = task.to_dict()
        data['overdue'] = task.is_overdue()
        return data, None

    @staticmethod
    def create_task(data):
        title = data.get('title')
        if not title: return None, 'Título é obrigatório'
        if len(title) < 3: return None, 'Título muito curto'
        if len(title) > 200: return None, 'Título muito longo'

        status = data.get('status', 'pending')
        priority = data.get('priority', 3)
        user_id = data.get('user_id')
        category_id = data.get('category_id')
        due_date = data.get('due_date')
        tags = data.get('tags')

        if status not in ['pending', 'in_progress', 'done', 'cancelled']:
            return None, 'Status inválido'

        if priority < 1 or priority > 5:
            return None, 'Prioridade deve ser entre 1 e 5'

        if user_id:
            if not User.query.get(user_id):
                return None, 'Usuário não encontrado'

        if category_id:
            if not Category.query.get(category_id):
                return None, 'Categoria não encontrada'

        task = Task()
        task.title = title
        task.description = data.get('description', '')
        task.status = status
        task.priority = priority
        task.user_id = user_id
        task.category_id = category_id

        if due_date:
            try:
                task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
            except:
                return None, 'Formato de data inválido. Use YYYY-MM-DD'

        if tags:
            if type(tags) == list:
                task.tags = ','.join(tags)
            else:
                task.tags = tags

        db.session.add(task)
        db.session.commit()
        return task.to_dict(), None

    @staticmethod
    def update_task(task_id, data):
        task = Task.query.get(task_id)
        if not task:
            return None, 'Task não encontrada'

        if 'title' in data:
            if len(data['title']) < 3: return None, 'Título muito curto'
            if len(data['title']) > 200: return None, 'Título muito longo'
            task.title = data['title']

        if 'description' in data:
            task.description = data['description']

        if 'status' in data:
            if data['status'] not in ['pending', 'in_progress', 'done', 'cancelled']:
                return None, 'Status inválido'
            task.status = data['status']

        if 'priority' in data:
            if data['priority'] < 1 or data['priority'] > 5:
                return None, 'Prioridade deve ser entre 1 e 5'
            task.priority = data['priority']

        if 'user_id' in data:
            if data['user_id'] and not User.query.get(data['user_id']):
                return None, 'Usuário não encontrado'
            task.user_id = data['user_id']

        if 'category_id' in data:
            if data['category_id'] and not Category.query.get(data['category_id']):
                return None, 'Categoria não encontrada'
            task.category_id = data['category_id']

        if 'due_date' in data:
            if data['due_date']:
                try:
                    task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
                except:
                    return None, 'Formato de data inválido'
            else:
                task.due_date = None

        if 'tags' in data:
            if type(data['tags']) == list:
                task.tags = ','.join(data['tags'])
            else:
                task.tags = data['tags']

        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task.to_dict(), None

    @staticmethod
    def delete_task(task_id):
        task = Task.query.get(task_id)
        if not task:
            return False, 'Task não encontrada'

        db.session.delete(task)
        db.session.commit()
        return True, None

    @staticmethod
    def search_tasks(query, status, priority, user_id):
        tasks = Task.query

        if query:
            tasks = tasks.filter(
                db.or_(
                    Task.title.like(f'%{query}%'),
                    Task.description.like(f'%{query}%')
                )
            )
        if status: tasks = tasks.filter(Task.status == status)
        if priority: tasks = tasks.filter(Task.priority == int(priority))
        if user_id: tasks = tasks.filter(Task.user_id == int(user_id))

        results = tasks.all()
        return [t.to_dict() for t in results]

    @staticmethod
    def get_stats():
        total = Task.query.count()
        pending = Task.query.filter_by(status='pending').count()
        in_progress = Task.query.filter_by(status='in_progress').count()
        done = Task.query.filter_by(status='done').count()
        cancelled = Task.query.filter_by(status='cancelled').count()

        all_tasks = Task.query.all()
        overdue_count = sum(1 for t in all_tasks if t.is_overdue())

        return {
            'total': total,
            'pending': pending,
            'in_progress': in_progress,
            'done': done,
            'cancelled': cancelled,
            'overdue': overdue_count,
            'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
        }
