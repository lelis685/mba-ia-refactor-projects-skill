from flask import Blueprint, request, jsonify
from controllers import task_controller

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    result, status_code = task_controller.get_all_tasks()
    return jsonify(result), status_code

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    result, status_code = task_controller.get_task_by_id(task_id)
    return jsonify(result), status_code

@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    result, status_code = task_controller.create_task(data)
    return jsonify(result), status_code

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    result, status_code = task_controller.update_task(task_id, data)
    return jsonify(result), status_code

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    result, status_code = task_controller.delete_task(task_id)
    return jsonify(result), status_code

@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    result, status_code = task_controller.search_tasks(request.args)
    return jsonify(result), status_code

@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    result, status_code = task_controller.get_task_stats()
    return jsonify(result), status_code
