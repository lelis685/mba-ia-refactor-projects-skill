from flask import request, jsonify
from models.order_model import OrderModel
from services.notification_service import NotificationService
from utils.exceptions import ValidationError

class OrderController:
    @staticmethod
    def create_order():
        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")

        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])

        if not usuario_id:
            raise ValidationError("Usuario ID é obrigatório")
        if not itens or len(itens) == 0:
            raise ValidationError("Pedido deve ter pelo menos 1 item")

        resultado = OrderModel.create(usuario_id, itens)

        if "erro" in resultado:
            raise ValidationError(resultado["erro"])

        NotificationService.send_order_creation_notifications(resultado["pedido_id"], usuario_id)

        return jsonify({
            "dados": resultado,
            "sucesso": True,
            "mensagem": "Pedido criado com sucesso"
        }), 201

    @staticmethod
    def list_user_orders(usuario_id):
        pedidos = OrderModel.get_by_user_id(usuario_id)
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    @staticmethod
    def list_all_orders():
        pedidos = OrderModel.get_all()
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    @staticmethod
    def update_order_status(pedido_id):
        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")
            
        novo_status = dados.get("status", "")

        if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
            raise ValidationError("Status inválido")

        OrderModel.update_status(pedido_id, novo_status)
        NotificationService.send_status_update_notifications(pedido_id, novo_status)

        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
