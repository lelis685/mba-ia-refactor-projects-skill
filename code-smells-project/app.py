from flask import Flask, jsonify, request
from flask_cors import CORS
import config
from database import get_db

# Blueprints
from routes import produto_bp, usuario_bp, pedido_bp

app = Flask(__name__)

# Configurações centralizadas e limpas do config.py (sem segredos em fallback no código)
if config.SECRET_KEY:
    app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["DEBUG"] = config.DEBUG
CORS(app)

# Registro dos Blueprints da arquitetura MVC
app.register_blueprint(produto_bp)
app.register_blueprint(usuario_bp)
app.register_blueprint(pedido_bp)

# --- GLOBAL ERROR HANDLER ---
# Centraliza todo o tratamento de exceções do sistema (Elimina duplicação DRY nos controllers)
@app.errorhandler(ValueError)
def handle_value_error(e):
    # Erros de validação ou de lógica de domínio
    return jsonify({"erro": str(e), "sucesso": False}), 400

@app.errorhandler(KeyError)
def handle_key_error(e):
    # Erros de recurso não encontrado
    mensagem = str(e).strip("'")
    return jsonify({"erro": mensagem, "sucesso": False}), 404

@app.errorhandler(PermissionError)
def handle_permission_error(e):
    # Falhas de login / credenciais inválidas
    return jsonify({"erro": str(e), "sucesso": False}), 401

@app.errorhandler(Exception)
def handle_generic_exception(e):
    # Erros inesperados ou do sistema: loga no servidor e envia resposta limpa de 500 sem vazar stack trace
    print(f"ERRO CRÍTICO NÃO TRATADO: {str(e)}")
    return jsonify({"erro": "Ocorreu um erro interno no servidor.", "sucesso": False}), 500


# --- ROTAS GERAIS E ADMINISTRATIVAS ---

@app.route("/")
def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health"
        }
    })

@app.route("/health", methods=["GET"])
def health_check():
    # Health check seguro: remove detalhes sensíveis como db_path e secret_key da resposta pública
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT 1")
    cursor.execute("SELECT COUNT(*) FROM produtos")
    produtos = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    usuarios = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM pedidos")
    pedidos = cursor.fetchone()[0]

    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produtos,
            "usuarios": usuarios,
            "pedidos": pedidos
        },
        "versao": "1.0.0"
    }), 200

@app.route("/admin/reset-db", methods=["POST"])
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


if __name__ == "__main__":
    get_db()
    print("=" * 50)
    print("SERVIDOR INICIADO (ARQUITETURA MVC)")
    print(f"Debug Mode: {config.DEBUG}")
    print("Rodando em http://localhost:5000")
    print("=" * 50)

    app.run(host="0.0.0.0", port=5000, debug=config.DEBUG)
