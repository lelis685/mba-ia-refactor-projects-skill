from flask import Blueprint, request, jsonify
from controllers import report_controller

report_bp = Blueprint('reports', __name__)

@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    result, status_code = report_controller.get_summary_report()
    return jsonify(result), status_code

@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    result, status_code = report_controller.get_user_report(user_id)
    return jsonify(result), status_code

@report_bp.route('/categories', methods=['GET'])
def get_categories():
    result, status_code = report_controller.get_all_categories()
    return jsonify(result), status_code

@report_bp.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    result, status_code = report_controller.create_category(data)
    return jsonify(result), status_code

@report_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    data = request.get_json()
    result, status_code = report_controller.update_category(cat_id, data)
    return jsonify(result), status_code

@report_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    result, status_code = report_controller.delete_category(cat_id)
    return jsonify(result), status_code
