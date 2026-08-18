from flask import Blueprint, jsonify, request
from controllers.produto_controller import ProdutoController

produto_bp = Blueprint("produto", __name__)

@produto_bp.route("/produtos", methods=["GET"])
def listar_produtos():
    produtos = ProdutoController.list_produtos()
    return jsonify({"dados": produtos, "sucesso": True}), 200

@produto_bp.route("/produtos/<int:id>", methods=["GET"])
def buscar_produto(id):
    produto = ProdutoController.get_produto(id)
    return jsonify({"dados": produto, "sucesso": True}), 200

@produto_bp.route("/produtos", methods=["POST"])
def criar_produto():
    dados = request.get_json()
    id_novo = ProdutoController.create_produto(dados)
    return jsonify({
        "dados": {"id": id_novo},
        "sucesso": True,
        "mensagem": "Produto criado"
    }), 201

@produto_bp.route("/produtos/<int:id>", methods=["PUT"])
def atualizar_produto(id):
    dados = request.get_json()
    ProdutoController.update_produto(id, dados)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

@produto_bp.route("/produtos/<int:id>", methods=["DELETE"])
def deletar_produto(id):
    ProdutoController.delete_produto(id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

@produto_bp.route("/produtos/busca", methods=["GET"])
def buscar_produtos():
    termo = request.args.get("q", "")
    categoria = request.args.get("categoria", None)
    preco_min = request.args.get("preco_min", None)
    preco_max = request.args.get("preco_max", None)

    if preco_min:
        preco_min = float(preco_min)
    if preco_max:
        preco_max = float(preco_max)

    resultados = ProdutoController.search_produtos(termo, categoria, preco_min, preco_max)
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
