# Referência: Playbook de Refatoração

## 1. Extrair Credenciais Hardcoded

**Anti-pattern:** `SECRET_KEY = 'minha-chave-super-secreta-123'`

**Transformação:** Mover para variáveis de ambiente.

**Antes (app.py):**
```python
app.config['SECRET_KEY'] = 'minha-chave-super-secreta-123'
```

**Depois (config.py):**
```python
import os
SECRET_KEY = os.getenv('SECRET_KEY', 'default-dev-key')
```
**Depois (app.py):**
```python
from config import SECRET_KEY
app.config['SECRET_KEY'] = SECRET_KEY
```

## 2. Separar Lógica de Negócio do Controller

**Anti-pattern:** Rota com lógica complexa.

**Transformação:** Mover lógica para o Controller.

**Antes (routes.py):**
```python
@app.route('/pedidos', methods=['POST'])
def criar_pedido():
    dados = request.get_json()
    # ... muita lógica de validação aqui ...
    # ... cálculo de total aqui ...
    # ... atualização de estoque aqui ...
    return jsonify({"mensagem": "Pedido criado"}), 201
```

**Depois (controllers/pedido_controller.py):**
```python
def create_pedido(dados):
    # ... lógica de validação ...
    # ... cálculo de total ...
    # ... atualização de estoque ...
    return novo_pedido

```
**Depois (routes/pedido_routes.py):**
```python
from controllers import pedido_controller

@app.route('/pedidos', methods=['POST'])
def criar_pedido_route():
    dados = request.get_json()
    resultado = pedido_controller.create_pedido(dados)
    if "erro" in resultado:
        return jsonify(resultado), 400
    return jsonify(resultado), 201
```

## 3. Isolar Acesso a Dados nos Models

**Anti-pattern:** Query SQL no Controller ou Rota.

**Transformação:** Mover a query para um método do Model.

**Antes (controllers.py):**
```python
def get_produto_por_id(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
    produto = cursor.fetchone()
    return produto
```

**Depois (models/produto_model.py):**
```python
from database import get_db

class ProdutoModel:
    @staticmethod
    def get_by_id(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
        return cursor.fetchone()
```
**Depois (controllers/produto_controller.py):**
```python
from models.produto_model import ProdutoModel

def get_produto(id):
    produto = ProdutoModel.get_by_id(id)
    # ... formatar resposta ...
    return produto_formatado
```
