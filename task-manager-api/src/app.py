from flask import Flask, jsonify
from flask_cors import CORS
from database import db
from config import Config
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
from routes.category_routes import category_bp
from utils.exceptions import APIError
from werkzeug.exceptions import HTTPException
import datetime

app = Flask(__name__)

# Load configurations from Config class
app.config.from_object(Config)

CORS(app)
db.init_app(app)

# Register Blueprints
app.register_blueprint(task_bp)
app.register_blueprint(user_bp)
app.register_blueprint(report_bp)
app.register_blueprint(category_bp)

# Centralized Error Handlers
@app.errorhandler(APIError)
def handle_api_error(error):
    return jsonify({'error': error.message}), error.status_code

@app.errorhandler(HTTPException)
def handle_http_exception(error):
    return jsonify({'error': error.description}), error.code

@app.errorhandler(Exception)
def handle_generic_exception(error):
    import traceback
    app.logger.error(f"Erro interno do servidor: {str(error)}\n{traceback.format_exc()}")
    return jsonify({'error': 'Erro interno do servidor'}), 500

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
