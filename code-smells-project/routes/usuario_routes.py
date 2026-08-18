from flask import Blueprint, jsonify, request
from controllers.usuario_controller import UsuarioController

usuario_bp = Blueprint("usuario", __name__)

@usuario_bp.route("/usuarios", methods=["GET"])
def listar_usuarios():
    usuarios = UsuarioController.list_usuarios()
    return jsonify({"dados": usuarios, "sucesso": True}), 200

@usuario_bp.route("/usuarios/<int:id>", methods=["GET"])
def buscar_usuario(id):
    usuario = UsuarioController.get_usuario(id)
    return jsonify({"dados": usuario, "sucesso": True}), 200

@usuario_bp.route("/usuarios", methods=["POST"])
def criar_usuario():
    dados = request.get_json()
    id_novo = UsuarioController.create_usuario(dados)
    return jsonify({"dados": {"id": id_novo}, "sucesso": True}), 201

@usuario_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json()
    usuario = UsuarioController.login(dados)
    return jsonify({
        "dados": usuario,
        "sucesso": True,
        "mensagem": "Login OK"
    }), 200
