from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import get_db
from utils.exceptions import ValidationError

# Import Blueprints
from routes.product_routes import product_bp
from routes.user_routes import user_bp
from routes.order_routes import order_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Register Blueprints
app.register_blueprint(product_bp)
app.register_blueprint(user_bp)
app.register_blueprint(order_bp)
app.register_blueprint(report_bp)
app.register_blueprint(system_bp)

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

# Centralized Error Handlers (Eliminates try/except repetition across controllers)
@app.errorhandler(ValidationError)
def handle_validation_error(e):
    return jsonify({"erro": e.message, "sucesso": False}), e.status_code

@app.errorhandler(Exception)
def handle_general_exception(e):
    print(f"ERRO CRITICO GLOBAL: {str(e)}")
    return jsonify({"erro": str(e), "sucesso": False}), 500

if __name__ == "__main__":
    # Ensure database is initialized before starting
    get_db()
    
    print("=" * 50)
    print("SERVIDOR INICIADO (ARQUITETURA MVC REFATORADA)")
    print(f"Rodando em http://localhost:{Config.PORT} | Debug: {Config.DEBUG}")
    print("=" * 50)

    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
