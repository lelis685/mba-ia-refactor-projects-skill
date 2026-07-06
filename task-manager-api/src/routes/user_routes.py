from flask import Blueprint, request, jsonify
from controllers.user_controller import UserController

user_bp = Blueprint('users', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    return jsonify(UserController.get_users()), 200

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    return jsonify(UserController.get_user(user_id)), 200

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    return jsonify(UserController.create_user(data)), 201

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    return jsonify(UserController.update_user(user_id, data)), 200

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    return jsonify(UserController.delete_user(user_id)), 200

@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    return jsonify(UserController.get_user_tasks(user_id)), 200

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    return jsonify(UserController.login(data)), 200
