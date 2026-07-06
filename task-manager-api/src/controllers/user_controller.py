import re
from models.user import User
from models.task import Task
from utils.exceptions import APIError

class UserController:
    @staticmethod
    def get_users():
        users = User.get_all()
        result = []
        for u in users:
            user_data = {
                'id': u.id,
                'name': u.name,
                'email': u.email,
                'role': u.role,
                'active': u.active,
                'created_at': str(u.created_at),
                'task_count': len(u.tasks)
            }
            result.append(user_data)
        return result

    @staticmethod
    def get_user(user_id):
        user = User.get_by_id(user_id)
        if not user:
            raise APIError('Usuário não encontrado', 404)

        data = user.to_dict()
        tasks = Task.query.filter_by(user_id=user_id).all()
        data['tasks'] = [t.to_dict() for t in tasks]
        return data

    @staticmethod
    def create_user(data):
        if not data:
            raise APIError('Dados inválidos', 400)

        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'user')

        if not name:
            raise APIError('Nome é obrigatório', 400)
        if not email:
            raise APIError('Email é obrigatório', 400)
        if not password:
            raise APIError('Senha é obrigatória', 400)

        if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
            raise APIError('Email inválido', 400)

        if len(password) < 4:
            raise APIError('Senha deve ter no mínimo 4 caracteres', 400)

        existing = User.find_by_email(email)
        if existing:
            raise APIError('Email já cadastrado', 409)

        if role not in ['user', 'admin', 'manager']:
            raise APIError('Role inválido', 400)

        user = User()
        user.name = name
        user.email = email
        user.set_password(password)
        user.role = role
        user.save()
        return user.to_dict()

    @staticmethod
    def update_user(user_id, data):
        user = User.get_by_id(user_id)
        if not user:
            raise APIError('Usuário não encontrado', 404)

        if not data:
            raise APIError('Dados inválidos', 400)

        if 'name' in data:
            user.name = data['name']

        if 'email' in data:
            email = data['email']
            if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
                raise APIError('Email inválido', 400)

            existing = User.find_by_email(email)
            if existing and existing.id != user_id:
                raise APIError('Email já cadastrado', 409)
            user.email = email

        if 'password' in data:
            password = data['password']
            if len(password) < 4:
                raise APIError('Senha muito curta', 400)
            user.set_password(password)

        if 'role' in data:
            role = data['role']
            if role not in ['user', 'admin', 'manager']:
                raise APIError('Role inválido', 400)
            user.role = role

        if 'active' in data:
            user.active = data['active']

        user.save()
        return user.to_dict()

    @staticmethod
    def delete_user(user_id):
        user = User.get_by_id(user_id)
        if not user:
            raise APIError('Usuário não encontrado', 404)
        user.delete()
        return {'message': 'Usuário deletado com sucesso'}

    @staticmethod
    def get_user_tasks(user_id):
        user = User.get_by_id(user_id)
        if not user:
            raise APIError('Usuário não encontrado', 404)

        tasks = Task.query.filter_by(user_id=user_id).all()
        return [t.to_dict() for t in tasks]

    @staticmethod
    def login(data):
        if not data:
            raise APIError('Dados inválidos', 400)

        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            raise APIError('Email e senha são obrigatórios', 400)

        user = User.find_by_email(email)
        if not user or not user.check_password(password):
            raise APIError('Credenciais inválidas', 401)

        if not user.active:
            raise APIError('Usuário inativo', 403)

        return {
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'token': 'fake-jwt-token-' + str(user.id)
        }
