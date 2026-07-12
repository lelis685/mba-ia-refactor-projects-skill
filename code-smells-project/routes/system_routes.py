from flask import Blueprint
from controllers.system_controller import SystemController

system_bp = Blueprint("system_bp", __name__)

system_bp.route("/health", methods=["GET"])(SystemController.health_check)
system_bp.route("/admin/reset-db", methods=["POST"])(SystemController.reset_database)
system_bp.route("/admin/query", methods=["POST"])(SystemController.executar_query)
