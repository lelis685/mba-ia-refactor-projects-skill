from flask import Blueprint, request, jsonify
from controllers.task_controller import TaskController

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    result = TaskController.get_all_tasks()
    return jsonify(result), 200

@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    data, err = TaskController.get_task_by_id(task_id)
    if err: return jsonify({'error': err}), 404
    return jsonify(data), 200

@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = TaskController.create_task(data)
    if err:
        status = 404 if 'encontrad' in err else 400
        return jsonify({'error': err}), status
    return jsonify(result), 201

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = TaskController.update_task(task_id, data)
    if err:
        status = 404 if 'encontrad' in err else 400
        return jsonify({'error': err}), status
    return jsonify(result), 200

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    success, err = TaskController.delete_task(task_id)
    if err: return jsonify({'error': err}), 404
    return jsonify({'message': 'Task deletada com sucesso'}), 200

@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    query = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    user_id = request.args.get('user_id', '')
    
    results = TaskController.search_tasks(query, status, priority, user_id)
    return jsonify(results), 200

@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    stats = TaskController.get_stats()
    return jsonify(stats), 200
