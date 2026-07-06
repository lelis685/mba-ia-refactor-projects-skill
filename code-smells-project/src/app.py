from flask import Flask, jsonify
from flask_cors import CORS
from config import SECRET_KEY, DEBUG, HOST, PORT
from database import get_db

# Inicializar o Flask
app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["DEBUG"] = DEBUG

# Habilitar CORS
CORS(app)

# Importar Blueprints de Rotas
from routes.produto_routes import produto_bp
from routes.usuario_routes import usuario_bp
from routes.pedido_routes import pedido_bp
from routes.relatorio_routes import relatorio_bp
from routes.admin_routes import admin_bp

# Registrar Blueprints
app.register_blueprint(produto_bp)
app.register_blueprint(usuario_bp)
app.register_blueprint(pedido_bp)
app.register_blueprint(relatorio_bp)
app.register_blueprint(admin_bp)

# Rota Principal (Home)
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

# Manipulador de Erros Global (Global Error Handler)
@app.errorhandler(Exception)
def handle_exception(e):
    # Logar o erro internamente no servidor de forma segura
    print(f"ERRO CRÍTICO SISTÊMICO: {str(e)}")
    
    # Retornar uma resposta genérica amigável ao invés de expor stack traces
    return jsonify({
        "erro": "Ocorreu um erro interno no servidor",
        "sucesso": False
    }), 500

if __name__ == "__main__":
    # Garantir que o banco de dados e as tabelas estejam criados
    get_db()
    
    print("=" * 50)
    print("SERVIDOR INICIADO (ARQUITETURA MVC REFATORADA)")
    print(f"Rodando em http://{HOST}:{PORT}")
    print("=" * 50)

    app.run(host=HOST, port=PORT, debug=DEBUG)
