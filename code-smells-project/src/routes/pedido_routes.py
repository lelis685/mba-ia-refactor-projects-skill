from flask import Blueprint
from controllers.pedido_controller import PedidoController

pedido_bp = Blueprint("pedidos", __name__)

pedido_bp.add_url_rule("/pedidos", "criar", PedidoController.criar, methods=["POST"])
pedido_bp.add_url_rule("/pedidos", "listar_todos", PedidoController.listar_todos, methods=["GET"])
pedido_bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_por_usuario", PedidoController.listar_por_usuario, methods=["GET"])
pedido_bp.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status", PedidoController.atualizar_status, methods=["PUT"])
