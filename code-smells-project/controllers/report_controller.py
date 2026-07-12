from flask import jsonify
from models.order_model import OrderModel

class ReportController:
    @staticmethod
    def sales_report():
        relatorio = OrderModel.get_sales_report()
        return jsonify({"dados": relatorio, "sucesso": True}), 200
