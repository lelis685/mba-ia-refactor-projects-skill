from flask import Flask
from flask_cors import CORS
from database import db
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
import config
import datetime
import traceback

app = Flask(__name__)

# Carrega todas as configurações do módulo config.py
app.config.from_object(config)

CORS(app)
db.init_app(app)

# Registra os blueprints das rotas
app.register_blueprint(task_bp)
app.register_blueprint(user_bp)
app.register_blueprint(report_bp)

# Manipulador centralizado de erros inesperados
@app.errorhandler(Exception)
def handle_unexpected_error(e):
    # Imprime o stack trace completo no console para fins de logging
    print("--- ERRO INESPERADO DETECTADO ---")
    traceback.print_exc()
    return {'error': 'Erro interno do servidor', 'message': str(e)}, 500

@app.route('/health')
def health():
    return {'status': 'ok', 'timestamp': str(datetime.datetime.now())}

@app.route('/')
def index():
    return {'message': 'Task Manager API', 'version': '1.0'}

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
