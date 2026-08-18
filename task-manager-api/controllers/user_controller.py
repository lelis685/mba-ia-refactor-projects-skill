from database import db
from models.user import User
from models.task import Task
import re

def get_all_users():
    users = User.query.all()
    result = []
    for u in users:
        result.append({
            'id': u.id,
            'name': u.name,
            'email': u.email,
            'role': u.role,
            'active': u.active,
            'created_at': str(u.created_at),
            'task_count': len(u.tasks)
        })
    return result, 200

def get_user_by_id(user_id):
    user = User.query.get(user_id)
    if not user:
        return {'error': 'Usuário não encontrado'}, 404

    data = user.to_dict()
    tasks = Task.query.filter_by(user_id=user_id).all()
    data['tasks'] = [t.to_dict() for t in tasks]
    return data, 200

def create_user(data):
    if not data:
        return {'error': 'Dados inválidos'}, 400

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'user')

    if not name:
        return {'error': 'Nome é obrigatório'}, 400
    if not email:
        return {'error': 'Email é obrigatório'}, 400
    if not password:
        return {'error': 'Senha é obrigatória'}, 400

    if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
        return {'error': 'Email inválido'}, 400

    if len(password) < 4:
        return {'error': 'Senha deve ter no mínimo 4 caracteres'}, 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return {'error': 'Email já cadastrado'}, 409

    if role not in ['user', 'admin', 'manager']:
        return {'error': 'Role inválido'}, 400

    user = User()
    user.name = name
    user.email = email
    user.set_password(password)
    user.role = role

    try:
        db.session.add(user)
        db.session.commit()
        return user.to_dict(), 201
    except Exception as e:
        db.session.rollback()
        raise e  # Will be caught by centralized error handler

def update_user(user_id, data):
    user = User.query.get(user_id)
    if not user:
        return {'error': 'Usuário não encontrado'}, 404

    if not data:
        return {'error': 'Dados inválidos'}, 400

    if 'name' in data:
        user.name = data['name']

    if 'email' in data:
        email = data['email']
        if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
            return {'error': 'Email inválido'}, 400

        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user_id:
            return {'error': 'Email já cadastrado'}, 409
        user.email = email

    if 'password' in data:
        password = data['password']
        if len(password) < 4:
            return {'error': 'Senha muito curta'}, 400
        user.set_password(password)

    if 'role' in data:
        role = data['role']
        if role not in ['user', 'admin', 'manager']:
            return {'error': 'Role inválido'}, 400
        user.role = role

    if 'active' in data:
        user.active = data['active']

    try:
        db.session.commit()
        return user.to_dict(), 200
    except Exception as e:
        db.session.rollback()
        raise e

def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return {'error': 'Usuário não encontrado'}, 404

    tasks = Task.query.filter_by(user_id=user_id).all()
    for t in tasks:
        db.session.delete(t)

    try:
        db.session.delete(user)
        db.session.commit()
        return {'message': 'Usuário deletado com sucesso'}, 200
    except Exception as e:
        db.session.rollback()
        raise e

def get_user_tasks(user_id):
    user = User.query.get(user_id)
    if not user:
        return {'error': 'Usuário não encontrado'}, 404

    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for t in tasks:
        task_data = {
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'status': t.status,
            'priority': t.priority,
            'created_at': str(t.created_at),
            'due_date': str(t.due_date) if t.due_date else None,
            'overdue': t.is_overdue()  # Eliminando a duplicação do DRY!
        }
        result.append(task_data)

    return result, 200

def login_user(data):
    if not data:
        return {'error': 'Dados inválidos'}, 400

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return {'error': 'Email e senha são obrigatórios'}, 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return {'error': 'Credenciais inválidas'}, 401

    if not user.check_password(password):
        return {'error': 'Credenciais inválidas'}, 401

    if not user.active:
        return {'error': 'Usuário inativo'}, 403

    return {
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': f'fake-jwt-token-{user.id}'
    }, 200
