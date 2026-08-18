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

> ⚠️ **ATENÇÃO CRÍTICA SOBRE SEGREDOS REAIS E DE PRODUÇÃO:**
> Ao extrair credenciais (como `SECRET_KEY`, chaves de API de terceiros, tokens de gateway ou senhas de bancos de dados), **nunca** mantenha o segredo real original ou de produção como valor padrão (*fallback*) no código. Também não utilize placeholders genéricos de fallback (como `"change_me_in_production"` ou `"dev-key-placeholder"`). A extração de segredos sensíveis deve ser feita de forma limpa e direta da variável de ambiente, forçando que ela venha estritamente do ambiente.
>
> *   **ERRADO (Vulnerável ou Poluído com placeholders):**
>     `SECRET_KEY = os.getenv('SECRET_KEY', 'minha-chave-super-secreta-123')`
>     `payment_key = process.env.PAYMENT_GATEWAY_KEY || "change_me_in_production"`
> *   **CORRETO (Seguro e Limpo):**
>     `SECRET_KEY = os.getenv('SECRET_KEY')` (sem fallback, o valor deve vir das variáveis de ambiente)
>     `payment_key = process.env.PAYMENT_GATEWAY_KEY` (extraído diretamente do ambiente)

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

## 4. Prevenir SQL Injection

**Anti-pattern:** Concatenação de strings para montar queries SQL.

**Transformação:** Utilizar parâmetros seguros (prepared statements).

**Antes (model.py):**
```python
def get_user_by_name(name):
    db = get_db()
    cursor = db.cursor()
    # VULNERÁVEL! name pode ser algo como "' OR 1=1 --"
    cursor.execute(f"SELECT * FROM users WHERE name = '{name}'")
    return cursor.fetchone()
```

**Depois (model.py):**
```python
def get_user_by_name(name):
    db = get_db()
    cursor = db.cursor()
    # SEGURO: O driver do banco de dados escapa o input.
    cursor.execute("SELECT * FROM users WHERE name = ?", (name,))
    return cursor.fetchone()
```

## 5. Refatorar God Class / God Method

**Anti-pattern:** Uma única classe ou método com múltiplas responsabilidades.

**Transformação:** Quebrar em classes e métodos menores com responsabilidade única (Princípio da Responsabilidade Única - SRP).

**Antes (monolith.py):**
```python
class ProcessadorPedido:
    def processar(self, pedido_data):
        # 1. Validação
        if not pedido_data.get('cliente_id'):
            raise ValueError("ID do cliente é obrigatório")
        # ... outras validações ...

        # 2. Lógica de negócio
        total = 0
        for item in pedido_data['itens']:
            total += item['preco'] * item['quantidade']
        if total > 1000:
            total *= 0.9 # Aplica desconto

        # 3. Acesso a dados
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO pedidos (cliente_id, total) VALUES (?, ?)",
                       (pedido_data['cliente_id'], total))
        db.commit()

        # 4. Envio de notificação
        # ... código para enviar email ...
        print(f"Pedido {cursor.lastrowid} criado e email enviado.")
```

**Depois (services.py, models.py):**
```python
# services/pedido_service.py
from models.pedido_model import PedidoModel

class PedidoService:
    @staticmethod
    def validar_pedido(dados):
        if not dados.get('cliente_id'):
            raise ValueError("ID do cliente é obrigatório")
        # ...

    @staticmethod
    def calcular_total(itens):
        total = sum(item['preco'] * item['quantidade'] for item in itens)
        if total > 1000:
            return total * 0.9
        return total

    @staticmethod
    def criar_novo_pedido(dados):
        PedidoService.validar_pedido(dados)
        total_calculado = PedidoService.calcular_total(dados['itens'])
        novo_pedido = PedidoModel.criar(dados['cliente_id'], total_calculado)
        # notificacao_service.enviar_email_confirmacao(novo_pedido) # Outro serviço
        return novo_pedido

# models/pedido_model.py
from database import get_db

class PedidoModel:
    @staticmethod
    def criar(cliente_id, total):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO pedidos (cliente_id, total) VALUES (?, ?)",
                       (cliente_id, total))
        db.commit()
        return {"id": cursor.lastrowid, "cliente_id": cliente_id, "total": total}
```

## 6. Reduzir Acoplamento com Injeção de Dependência

**Anti-pattern:** Módulos que instanciam suas dependências diretamente.

**Transformação:** Inverter o controle, recebendo as dependências como parâmetros (Injeção de Dependência).

**Antes (report_generator.py):**
```python
from database import MySQLDatabase # Acoplado a uma implementação concreta

class GeradorRelatorio:
    def gerar(self):
        db = MySQLDatabase() # Instanciação direta
        dados = db.query("SELECT * FROM vendas")
        # ... formata o relatório ...
        return relatorio
```

**Depois (report_generator.py):**
```python
class GeradorRelatorio:
    def __init__(self, db_connection): # Dependência é injetada
        self.db = db_connection

    def gerar(self):
        dados = self.db.query("SELECT * FROM vendas")
        # ... formata o relatório ...
        return relatorio

# Uso
from database import MySQLDatabase, PostgresDatabase

db_mysql = MySQLDatabase()
gerador_mysql = GeradorRelatorio(db_mysql)

db_pg = PostgresDatabase() # Fácil de trocar a dependência
gerador_pg = GeradorRelatorio(db_pg)
```

## 7. Evitar Duplicação de Código (DRY)

**Anti-pattern:** Blocos de código idênticos ou muito similares repetidos.

**Transformação:** Extrair o código repetido para uma função ou classe auxiliar.

**Antes (routes.py):**
```python
@app.route('/usuarios', methods=['POST'])
def criar_usuario():
    dados = request.get_json()
    # Bloco de validação repetido
    if not dados.get('nome') or len(dados['nome']) < 3:
        return jsonify({"erro": "Nome inválido"}), 400
    if not dados.get('email') or '@' not in dados['email']:
        return jsonify({"erro": "Email inválido"}), 400
    # ... cria usuário ...

@app.route('/usuarios/<int:id>', methods=['PUT'])
def atualizar_usuario(id):
    dados = request.get_json()
    # Bloco de validação repetido
    if not dados.get('nome') or len(dados['nome']) < 3:
        return jsonify({"erro": "Nome inválido"}), 400
    if not dados.get('email') or '@' not in dados['email']:
        return jsonify({"erro": "Email inválido"}), 400
    # ... atualiza usuário ...
```

**Depois (utils/validators.py, routes.py):**
```python
# utils/validators.py
def validar_payload_usuario(dados):
    erros = []
    if not dados.get('nome') or len(dados['nome']) < 3:
        erros.append("Nome inválido")
    if not dados.get('email') or '@' not in dados['email']:
        erros.append("Email inválido")
    return erros

# routes.py
from utils.validators import validar_payload_usuario

@app.route('/usuarios', methods=['POST'])
def criar_usuario():
    dados = request.get_json()
    erros = validar_payload_usuario(dados)
    if erros:
        return jsonify({"erros": erros}), 400
    # ... cria usuário ...

@app.route('/usuarios/<int:id>', methods=['PUT'])
def atualizar_usuario(id):
    dados = request.get_json()
    erros = validar_payload_usuario(dados)
    if erros:
        return jsonify({"erros": erros}), 400
    # ... atualiza usuário ...
```

## 8. Corrigir Queries N+1

**Anti-pattern:** Executar uma query para cada item de um loop.

**Transformação:** Buscar todos os dados necessários de uma vez antes do loop (eager loading).

**Antes (controller.py):**
```python
def listar_posts_com_autores():
    posts = PostModel.get_all() # Pega todos os posts (1 query)
    resultado = []
    for post in posts:
        # Para cada post, faz uma nova query para buscar o autor (N queries)
        autor = AutorModel.get_by_id(post.autor_id)
        resultado.append({"titulo": post.titulo, "autor": autor.nome})
    return resultado
```

**Depois (controller.py, model.py):**
```python
# models/post_model.py
class PostModel:
    @staticmethod
    def get_all_with_autores():
        db = get_db()
        cursor = db.cursor()
        # Uma única query com JOIN para buscar tudo de uma vez
        sql = "SELECT p.titulo, a.nome FROM posts p JOIN autores a ON p.autor_id = a.id"
        cursor.execute(sql)
        return cursor.fetchall()

# controller.py
def listar_posts_com_autores_otimizado():
    # Apenas 1 query ao banco de dados
    posts_com_autores = PostModel.get_all_with_autores()
    return [{"titulo": p.titulo, "autor": p.nome} for p in posts_com_autores]
```

## 9. Remover Magic Numbers

**Anti-pattern:** Usar números literais sem um significado explícito.

**Transformação:** Substituir por constantes nomeadas ou Enums.

**Antes (service.py):**
```python
def processar_status_pagamento(status_code):
    if status_code == 1:
        print("Pagamento Aprovado")
    elif status_code == 2:
        print("Pagamento Recusado")
    elif status_code == 3:
        print("Pagamento Pendente")
```

**Depois (constants.py, service.py):**
```python
# constants.py
from enum import Enum

class StatusPagamento(Enum):
    APROVADO = 1
    RECUSADO = 2
    PENDENTE = 3

# service.py
from constants import StatusPagamento

def processar_status_pagamento(status):
    if status == StatusPagamento.APROVADO:
        print("Pagamento Aprovado")
    elif status == StatusPagamento.RECUSADO:
        print("Pagamento Recusado")
    elif status == StatusPagamento.PENDENTE:
        print("Pagamento Pendente")
```

## 10. Melhorar Nomenclatura

**Anti-pattern:** Nomes de variáveis, funções ou classes que não revelam sua intenção.

**Transformação:** Utilizar nomes descritivos e consistentes.

**Antes:**
```python
class Manager:
    def __init__(self, data):
        self.d = data

    def handle(self):
        # ...
        pass

list1 = [...]
temp_data = {}
```

**Depois:**
```python
class UserManager:
    def __init__(self, user_list):
        self.users = user_list

    def deactivate_overdue_accounts(self):
        # ...
        pass

active_users = [...]
user_profile_cache = {}
```

## 11. Substituir APIs Obsoletas

**Anti-pattern:** Uso de bibliotecas ou funções marcadas como *deprecated*.

**Transformação:** Adotar a alternativa moderna recomendada pela documentação.

**Antes (usando `request` em Node.js - obsoleto):**
```javascript
const request = require('request');

request('http://api.example.com/data', { json: true }, (err, res, body) => {
  if (err) { return console.log(err); }
  console.log(body.url);
});
```

**Depois (usando `axios` ou `node-fetch` em Node.js):**
```javascript
const axios = require('axios');

async function fetchData() {
  try {
    const response = await axios.get('http://api.example.com/data');
    console.log(response.data.url);
  } catch (error) {
    console.error(error);
  }
}

fetchData();
```
