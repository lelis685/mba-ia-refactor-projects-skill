from flask import request, jsonify
from database import get_db
from config import Config

class SystemController:
    @staticmethod
    def health_check():
        db = get_db()
        cursor = db.cursor()
        
        # Consultas rápidas para status do banco
        cursor.execute("SELECT 1")
        cursor.execute("SELECT COUNT(*) FROM produtos")
        produtos = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        usuarios = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM pedidos")
        pedidos = cursor.fetchone()[0]

        # Resposta limpa sem vazamento de segredos (conforme Auditoria)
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

    @staticmethod
    def reset_database():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM itens_pedido")
        cursor.execute("DELETE FROM pedidos")
        cursor.execute("DELETE FROM produtos")
        cursor.execute("DELETE FROM usuarios")
        db.commit()
        print("!!! BANCO DE DADOS RESETADO !!!")
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200

    @staticmethod
    def executar_query():
        dados = request.get_json()
        query = dados.get("sql", "")
        if not query:
            return jsonify({"erro": "Query não informada"}), 400

        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute(query)
            if query.strip().upper().startswith("SELECT"):
                rows = cursor.fetchall()
                result = [dict(row) for row in rows]
                return jsonify({"dados": result, "sucesso": True}), 200
            else:
                db.commit()
                return jsonify({"mensagem": "Query executada", "sucesso": True}), 200
        except Exception as e:
            return jsonify({"erro": str(e)}), 500
