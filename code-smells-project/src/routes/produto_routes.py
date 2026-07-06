from flask import Blueprint
from controllers.produto_controller import ProdutoController

produto_bp = Blueprint("produtos", __name__)

produto_bp.add_url_rule("/produtos", "listar", ProdutoController.listar, methods=["GET"])
produto_bp.add_url_rule("/produtos/busca", "buscar", ProdutoController.buscar, methods=["GET"])
produto_bp.add_url_rule("/produtos/<int:id>", "buscar_por_id", ProdutoController.buscar_por_id, methods=["GET"])
produto_bp.add_url_rule("/produtos", "criar", ProdutoController.criar, methods=["POST"])
produto_bp.add_url_rule("/produtos/<int:id>", "atualizar", ProdutoController.atualizar, methods=["PUT"])
produto_bp.add_url_rule("/produtos/<int:id>", "deletar", ProdutoController.deletar, methods=["DELETE"])
