from flask import Blueprint
from controllers.report_controller import ReportController

report_bp = Blueprint("report_bp", __name__)

report_bp.route("/relatorios/vendas", methods=["GET"])(ReportController.sales_report)
