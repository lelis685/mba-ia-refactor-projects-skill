from models.task import Task
from models.user import User
from models.category import Category
from utils.exceptions import APIError
from datetime import datetime

class TaskController:
    @staticmethod
    def get_tasks():
        tasks = Task.get_all()
        result = []
        for t in tasks:
            task_data = t.to_dict()
            task_data['user_name'] = t.user.name if t.user else None
            task_data['category_name'] = t.category.name if t.category else None
            result.append(task_data)
        return result

    @staticmethod
    def get_task(task_id):
        task = Task.get_by_id(task_id)
        if not task:
            raise APIError('Task não encontrada', 404)
        return task.to_dict()

    @staticmethod
    def create_task(data):
        if not data:
            raise APIError('Dados inválidos', 400)

        title = data.get('title')
        if not title:
            raise APIError('Título é obrigatório', 400)
        if len(title) < 3:
            raise APIError('Título muito curto', 400)
        if len(title) > 200:
            raise APIError('Título muito longo', 400)

        status = data.get('status', 'pending')
        if status not in ['pending', 'in_progress', 'done', 'cancelled']:
            raise APIError('Status inválido', 400)

        priority = data.get('priority', 3)
        if priority < 1 or priority > 5:
            raise APIError('Prioridade deve ser entre 1 e 5', 400)

        user_id = data.get('user_id')
        if user_id:
            user = User.get_by_id(user_id)
            if not user:
                raise APIError('Usuário não encontrado', 404)

        category_id = data.get('category_id')
        if category_id:
            cat = Category.get_by_id(category_id)
            if not cat:
                raise APIError('Categoria não encontrada', 404)

        task = Task()
        task.title = title
        task.description = data.get('description', '')
        task.status = status
        task.priority = priority
        task.user_id = user_id
        task.category_id = category_id

        due_date = data.get('due_date')
        if due_date:
            try:
                task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
            except:
                raise APIError('Formato de data inválido. Use YYYY-MM-DD', 400)

        tags = data.get('tags')
        if tags:
            if isinstance(tags, list):
                task.tags = ','.join(tags)
            else:
                task.tags = tags

        task.save()
        print(f"Task criada: {task.id} - {task.title}")
        return task.to_dict()

    @staticmethod
    def update_task(task_id, data):
        task = Task.get_by_id(task_id)
        if not task:
            raise APIError('Task não encontrada', 404)

        if not data:
            raise APIError('Dados inválidos', 400)

        if 'title' in data:
            title = data['title']
            if len(title) < 3:
                raise APIError('Título muito curto', 400)
            if len(title) > 200:
                raise APIError('Título muito longo', 400)
            task.title = title

        if 'description' in data:
            task.description = data['description']

        if 'status' in data:
            status = data['status']
            if status not in ['pending', 'in_progress', 'done', 'cancelled']:
                raise APIError('Status inválido', 400)
            task.status = status

        if 'priority' in data:
            priority = data['priority']
            if priority < 1 or priority > 5:
                raise APIError('Prioridade deve ser entre 1 e 5', 400)
            task.priority = priority

        if 'user_id' in data:
            user_id = data['user_id']
            if user_id:
                user = User.get_by_id(user_id)
                if not user:
                    raise APIError('Usuário não encontrado', 404)
            task.user_id = user_id

        if 'category_id' in data:
            category_id = data['category_id']
            if category_id:
                cat = Category.get_by_id(category_id)
                if not cat:
                    raise APIError('Categoria não encontrada', 404)
            task.category_id = category_id

        if 'due_date' in data:
            due_date = data['due_date']
            if due_date:
                try:
                    task.due_date = datetime.strptime(due_date, '%Y-%m-%d')
                except:
                    raise APIError('Formato de data inválido', 400)
            else:
                task.due_date = None

        if 'tags' in data:
            tags = data['tags']
            if isinstance(tags, list):
                task.tags = ','.join(tags)
            else:
                task.tags = tags

        task.updated_at = datetime.utcnow()
        task.save()
        print(f"Task atualizada: {task.id}")
        return task.to_dict()

    @staticmethod
    def delete_task(task_id):
        task = Task.get_by_id(task_id)
        if not task:
            raise APIError('Task não encontrada', 404)
        task.delete()
        print(f"Task deletada: {task_id}")
        return {'message': 'Task deletada com sucesso'}

    @staticmethod
    def search_tasks(args):
        query = args.get('q', '')
        status = args.get('status', '')
        priority = args.get('priority', '')
        user_id = args.get('user_id', '')

        results = Task.filter_tasks(
            query=query,
            status=status,
            priority=priority,
            user_id=user_id
        )
        return [t.to_dict() for t in results]

    @staticmethod
    def task_stats():
        total = Task.query.count()
        pending = Task.query.filter_by(status='pending').count()
        in_progress = Task.query.filter_by(status='in_progress').count()
        done = Task.query.filter_by(status='done').count()
        cancelled = Task.query.filter_by(status='cancelled').count()

        all_tasks = Task.get_all()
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
