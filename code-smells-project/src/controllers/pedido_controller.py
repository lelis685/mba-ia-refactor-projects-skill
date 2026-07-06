from flask import request, jsonify
from models.pedido_model import PedidoModel

class NotificationService:
    @staticmethod
    def notify_pedido_criado(pedido_id, usuario_id):
        print(f"ENVIANDO EMAIL: Pedido {pedido_id} criado para usuario {usuario_id}")
        print("ENVIANDO SMS: Seu pedido foi recebido!")
        print("ENVIANDO PUSH: Novo pedido recebido pelo sistema")

    @staticmethod
    def notify_status_atualizado(pedido_id, novo_status):
        if novo_status == "aprovado":
            print(f"NOTIFICAÇÃO: Pedido {pedido_id} foi aprovado! Preparar envio.")
        elif novo_status == "cancelado":
            print(f"NOTIFICAÇÃO: Pedido {pedido_id} cancelado. Devolver estoque.")


class PedidoController:
    @classmethod
    def criar(cls):
        dados = request.get_json()
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400

        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])

        if not usuario_id:
            return jsonify({"erro": "Usuario ID é obrigatório"}), 400
        if not itens or len(itens) == 0:
            return jsonify({"erro": "Pedido deve ter pelo menos 1 item"}), 400

        resultado = PedidoModel.criar(usuario_id, itens)

        if "erro" in resultado:
            return jsonify({"erro": resultado["erro"], "sucesso": False}), 400

        # Enviar notificações desacopladas
        NotificationService.notify_pedido_criado(resultado["pedido_id"], usuario_id)

        return jsonify({
            "dados": resultado,
            "sucesso": True,
            "mensagem": "Pedido criado com sucesso"
        }), 201

    @classmethod
    def listar_por_usuario(cls, usuario_id):
        pedidos = PedidoModel.get_por_usuario(usuario_id)
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    @classmethod
    def listar_todos(cls):
        pedidos = PedidoModel.get_todos()
        return jsonify({"dados": pedidos, "sucesso": True}), 200

    @classmethod
    def atualizar_status(cls, pedido_id):
        dados = request.get_json()
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400

        novo_status = dados.get("status", "")
        if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
            return jsonify({"erro": "Status inválido"}), 400

        PedidoModel.atualizar_status(pedido_id, novo_status)

        # Enviar notificações desacopladas
        NotificationService.notify_status_atualizado(pedido_id, novo_status)

        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
