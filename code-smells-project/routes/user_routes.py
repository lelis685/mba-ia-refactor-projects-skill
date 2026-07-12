from flask import Blueprint
from controllers.user_controller import UserController

user_bp = Blueprint("user_bp", __name__)

user_bp.route("/usuarios", methods=["GET"])(UserController.list_users)
user_bp.route("/usuarios/<int:user_id>", methods=["GET"])(UserController.get_user)
user_bp.route("/usuarios", methods=["POST"])(UserController.create_user)
user_bp.route("/login", methods=["POST"])(UserController.login)
