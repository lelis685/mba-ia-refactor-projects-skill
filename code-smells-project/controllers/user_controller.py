from flask import request, jsonify
from models.user_model import UserModel
from utils.exceptions import ValidationError

class UserController:
    @staticmethod
    def list_users():
        usuarios = UserModel.get_all()
        return jsonify({"dados": usuarios, "sucesso": True}), 200

    @staticmethod
    def get_user(user_id):
        usuario = UserModel.get_by_id(user_id)
        if not usuario:
            return jsonify({"erro": "Usuário não encontrado"}), 404
        return jsonify({"dados": usuario, "sucesso": True}), 200

    @staticmethod
    def create_user():
        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")

        nome = dados.get("nome", "")
        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not nome or not email or not senha:
            raise ValidationError("Nome, email e senha são obrigatórios")

        new_id = UserModel.create(nome, email, senha)
        return jsonify({"dados": {"id": new_id}, "sucesso": True}), 201

    @staticmethod
    def login():
        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")

        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not email or not senha:
            raise ValidationError("Email e senha são obrigatórios")

        usuario = UserModel.get_by_email_and_senha(email, senha)
        if usuario:
            return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
        else:
            return jsonify({"erro": "Email ou senha inválidos", "sucesso": False}), 401
