
from flask import Blueprint
from controllers.usuario_controller import UsuarioController

usuario_bp = Blueprint("usuarios", __name__)

usuario_bp.add_url_rule("/usuarios", "listar", UsuarioController.listar, methods=["GET"])
usuario_bp.add_url_rule("/usuarios/<int:id>", "buscar_por_id", UsuarioController.buscar_por_id, methods=["GET"])
usuario_bp.add_url_rule("/usuarios", "criar", UsuarioController.criar, methods=["POST"])
usuario_bp.add_url_rule("/login", "login", UsuarioController.login, methods=["POST"])
