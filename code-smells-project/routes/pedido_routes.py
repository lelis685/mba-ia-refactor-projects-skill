from flask import Blueprint, jsonify, request
from controllers.pedido_controller import PedidoController

pedido_bp = Blueprint("pedido", __name__)

@pedido_bp.route("/pedidos", methods=["POST"])
def criar_pedido():
    dados = request.get_json()
    resultado = PedidoController.create_pedido(dados)
    return jsonify({
        "dados": resultado,
        "sucesso": True,
        "mensagem": "Pedido criado com sucesso"
    }), 201

@pedido_bp.route("/pedidos", methods=["GET"])
def listar_todos_pedidos():
    pedidos = PedidoController.list_all_pedidos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200

@pedido_bp.route("/pedidos/usuario/<int:usuario_id>", methods=["GET"])
def listar_pedidos_usuario(usuario_id):
    pedidos = PedidoController.list_pedidos_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200

@pedido_bp.route("/pedidos/<int:pedido_id>/status", methods=["PUT"])
def atualizar_status_pedido(pedido_id):
    dados = request.get_json()
    PedidoController.update_status_pedido(pedido_id, dados)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200

@pedido_bp.route("/relatorios/vendas", methods=["GET"])
def relatorio_vendas():
    relatorio = PedidoController.get_sales_report()
    return jsonify({"dados": relatorio, "sucesso": True}), 200
