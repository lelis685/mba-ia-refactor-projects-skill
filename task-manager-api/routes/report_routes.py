from flask import Blueprint, request, jsonify
from controllers.report_controller import ReportController

report_bp = Blueprint('reports', __name__)

@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    report = ReportController.generate_summary()
    return jsonify(report), 200

@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    report, err = ReportController.generate_user_report(user_id)
    if err: return jsonify({'error': err}), 404
    return jsonify(report), 200

@report_bp.route('/categories', methods=['GET'])
def get_categories():
    result = ReportController.get_all_categories()
    return jsonify(result), 200

@report_bp.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    
    result, err = ReportController.create_category(data)
    if err: return jsonify({'error': err}), 400
    return jsonify(result), 201

@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400

    result, err = ReportController.update_category(cat_id, data)
    if err: return jsonify({'error': err}), 404
    return jsonify(result), 200

@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    success, err = ReportController.delete_category(cat_id)
    if err: return jsonify({'error': err}), 404
    return jsonify({'message': 'Categoria deletada'}), 200
