from flask import Blueprint
from controllers.order_controller import OrderController

order_bp = Blueprint("order_bp", __name__)

order_bp.route("/pedidos", methods=["POST"])(OrderController.create_order)
order_bp.route("/pedidos", methods=["GET"])(OrderController.list_all_orders)
order_bp.route("/pedidos/usuario/<int:usuario_id>", methods=["GET"])(OrderController.list_user_orders)
order_bp.route("/pedidos/<int:pedido_id>/status", methods=["PUT"])(OrderController.update_order_status)
