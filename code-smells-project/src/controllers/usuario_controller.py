from flask import request, jsonify
from models.usuario_model import UsuarioModel

class UsuarioController:
    @classmethod
    def listar(cls):
        usuarios = UsuarioModel.get_todos()
        return jsonify({"dados": usuarios, "sucesso": True}), 200

    @classmethod
    def buscar_por_id(cls, id):
        usuario = UsuarioModel.get_por_id(id)
        if usuario:
            return jsonify({"dados": usuario, "sucesso": True}), 200
        return jsonify({"erro": "Usuário não encontrado"}), 404

    @classmethod
    def criar(cls):
        dados = request.get_json()
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400

        nome = dados.get("nome", "")
        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not nome or not email or not senha:
            return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400

        novo_id = UsuarioModel.criar(nome, email, senha)
        print(f"Usuário criado: {email}")
        return jsonify({"dados": {"id": novo_id}, "sucesso": True}), 201

    @classmethod
    def login(cls):
        dados = request.get_json()
        if not dados:
            return jsonify({"erro": "Dados inválidos"}), 400

        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not email or not senha:
            return jsonify({"erro": "Email e senha são obrigatórios"}), 400

        usuario = UsuarioModel.login(email, senha)
        if usuario:
            print(f"Login bem-sucedido: {email}")
            return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
        
        print(f"Login falhou: {email}")
        return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
