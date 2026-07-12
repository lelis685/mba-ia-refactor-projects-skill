from database import db
from models.user import User
from models.task import Task
import re

class UserController:
    @staticmethod
    def get_all_users():
        users = User.query.all()
        result = []
        for u in users:
            user_data = u.to_dict()
            user_data['task_count'] = len(u.tasks)
            result.append(user_data)
        return result

    @staticmethod
    def get_user_by_id(user_id):
        user = User.query.get(user_id)
        if not user:
            return None, 'Usuário não encontrado'
        
        data = user.to_dict()
        tasks = Task.query.filter_by(user_id=user_id).all()
        data['tasks'] = [t.to_dict() for t in tasks]
        return data, None

    @staticmethod
    def create_user(data):
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'user')

        if not name: return None, 'Nome é obrigatório'
        if not email: return None, 'Email é obrigatório'
        if not password: return None, 'Senha é obrigatória'

        if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
            return None, 'Email inválido'

        if len(password) < 4:
            return None, 'Senha deve ter no mínimo 4 caracteres'

        existing = User.query.filter_by(email=email).first()
        if existing:
            return None, 'Email já cadastrado'

        if role not in ['user', 'admin', 'manager']:
            return None, 'Role inválido'

        user = User()
        user.name = name
        user.email = email
        user.set_password(password)
        user.role = role

        db.session.add(user)
        db.session.commit()
        return user.to_dict(), None

    @staticmethod
    def update_user(user_id, data):
        user = User.query.get(user_id)
        if not user:
            return None, 'Usuário não encontrado'

        if 'name' in data:
            user.name = data['name']

        if 'email' in data:
            if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', data['email']):
                return None, 'Email inválido'
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != user_id:
                return None, 'Email já cadastrado'
            user.email = data['email']

        if 'password' in data:
            if len(data['password']) < 4:
                return None, 'Senha muito curta'
            user.set_password(data['password'])

        if 'role' in data:
            if data['role'] not in ['user', 'admin', 'manager']:
                return None, 'Role inválido'
            user.role = data['role']

        if 'active' in data:
            user.active = data['active']

        db.session.commit()
        return user.to_dict(), None

    @staticmethod
    def delete_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return False, 'Usuário não encontrado'

        tasks = Task.query.filter_by(user_id=user_id).all()
        for t in tasks:
            db.session.delete(t)

        db.session.delete(user)
        db.session.commit()
        return True, None

    @staticmethod
    def get_user_tasks(user_id):
        user = User.query.get(user_id)
        if not user:
            return None, 'Usuário não encontrado'

        tasks = Task.query.filter_by(user_id=user_id).all()
        result = []
        for t in tasks:
            task_data = t.to_dict()
            task_data['overdue'] = t.is_overdue()
            result.append(task_data)
        
        return result, None

    @staticmethod
    def login(data):
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return None, 'Email e senha são obrigatórios'

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return None, 'Credenciais inválidas'

        if not user.active:
            return None, 'Usuário inativo'

        return {
            'user': user.to_dict(),
            'token': 'fake-jwt-token-' + str(user.id)
        }, None
