from flask import Blueprint, request, jsonify
from controllers.category_controller import CategoryController

category_bp = Blueprint('categories', __name__)

@category_bp.route('/categories', methods=['GET'])
def get_categories():
    return jsonify(CategoryController.get_categories()), 200

@category_bp.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    return jsonify(CategoryController.create_category(data)), 201

@category_bp.route('/categories/<int:cat_id>', methods=['PUT'])
def update_category(cat_id):
    data = request.get_json()
    return jsonify(CategoryController.update_category(cat_id, data)), 200

@category_bp.route('/categories/<int:cat_id>', methods=['DELETE'])
def delete_category(cat_id):
    return jsonify(CategoryController.delete_category(cat_id)), 200
