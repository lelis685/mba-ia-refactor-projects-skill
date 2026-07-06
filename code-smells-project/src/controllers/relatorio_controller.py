from flask import jsonify
from models.relatorio_model import RelatorioModel
from database import get_db

class RelatorioController:
    @classmethod
    def relatorio_vendas(cls):
        relatorio = RelatorioModel.obter_relatorio_vendas()
        return jsonify({"dados": relatorio, "sucesso": True}), 200

    @classmethod
    def health_check(cls):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT 1")
        
        # Obter contagens de forma segura
        cursor.execute("SELECT COUNT(*) FROM produtos")
        produtos = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        usuarios = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM pedidos")
        pedidos = cursor.fetchone()[0]

        # Retornar dados do health check sem vazar credenciais ou caminhos sensíveis
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": produtos,
                "usuarios": usuarios,
                "pedidos": pedidos
            },
            "versao": "1.0.0",
            "ambiente": "producao"
        }), 200
