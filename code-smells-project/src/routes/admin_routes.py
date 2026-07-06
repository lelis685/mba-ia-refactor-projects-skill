from flask import Blueprint, jsonify
from database import get_db, seed_db

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/admin/reset-db", methods=["POST"])
def reset_database():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM itens_pedido")
    cursor.execute("DELETE FROM pedidos")
    cursor.execute("DELETE FROM produtos")
    cursor.execute("DELETE FROM usuarios")
    db.commit()
    
    # Re-semear dados iniciais limpos
    seed_db(db)
    
    print("!!! BANCO DE DADOS RESETADO E RE-POPULADO !!!")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200
