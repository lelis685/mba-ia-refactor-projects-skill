from flask import Blueprint, request, jsonify
from controllers.user_controller import UserController

user_bp = Blueprint('users', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    result = UserController.get_all_users()
    return jsonify(result), 200

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    data, err = UserController.get_user_by_id(user_id)
    if err: return jsonify({'error': err}), 404
    return jsonify(data), 200

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = UserController.create_user(data)
    if err:
        status = 409 if 'cadastrado' in err else 400
        return jsonify({'error': err}), status
    
    return jsonify(result), 201

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = UserController.update_user(user_id, data)
    if err:
        status = 404 if 'encontrado' in err else (409 if 'cadastrado' in err else 400)
        return jsonify({'error': err}), status
    
    return jsonify(result), 200

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    success, err = UserController.delete_user(user_id)
    if err: return jsonify({'error': err}), 404
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200

@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    result, err = UserController.get_user_tasks(user_id)
    if err: return jsonify({'error': err}), 404
    return jsonify(result), 200

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = UserController.login(data)
    if err:
        status = 403 if 'inativo' in err else (401 if 'Credenciais' in err else 400)
        return jsonify({'error': err}), status
    
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': result['user'],
        'token': result['token']
    }), 200
