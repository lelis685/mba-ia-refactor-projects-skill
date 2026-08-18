from flask import Blueprint, request, jsonify
from controllers import user_controller

user_bp = Blueprint('users', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    result, status_code = user_controller.get_all_users()
    return jsonify(result), status_code

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    result, status_code = user_controller.get_user_by_id(user_id)
    return jsonify(result), status_code

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    result, status_code = user_controller.create_user(data)
    return jsonify(result), status_code

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    result, status_code = user_controller.update_user(user_id, data)
    return jsonify(result), status_code

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    result, status_code = user_controller.delete_user(user_id)
    return jsonify(result), status_code

@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    result, status_code = user_controller.get_user_tasks(user_id)
    return jsonify(result), status_code

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    result, status_code = user_controller.login_user(data)
    return jsonify(result), status_code
