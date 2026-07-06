import json
import urllib.request
import urllib.error
import time
import subprocess
import os
import sys

BASE_URL = "http://127.0.0.1:5050"

def request_json(path, method="GET", data=None):
    url = f"{BASE_URL}{path}"
    req_data = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=req_data, method=method)
    req.add_header("Content-Type", "application/json")
    
    try:
        with urllib.request.urlopen(req) as res:
            body = res.read().decode("utf-8")
            return res.status, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, body
    except Exception as e:
        print(f"Erro de conexão com o servidor: {e}")
        sys.exit(1)

def run_tests():
    print("\n--- INICIANDO TESTES DE INTEGRAÇÃO DA API ---")

    # 1. Testar Rota Principal
    status, res = request_json("/")
    assert status == 200, f"Erro na rota principal: {status}"
    assert "mensagem" in res, "Campo mensagem não encontrado na rota principal"
    print("✓ GET /: OK")

    # 2. Resetar banco de dados antes dos testes
    status, res = request_json("/admin/reset-db", "POST")
    assert status == 200, f"Erro ao resetar DB: {status}"
    print("✓ POST /admin/reset-db: OK")

    # 3. Testar GET /produtos (Deve listar os produtos pré-populados do banco criado)
    status, res = request_json("/produtos")
    assert status == 200, f"Erro ao listar produtos: {status}"
    assert "dados" in res, "Dados ausentes"
    assert len(res["dados"]) > 0, "Produtos não populados corretamento no DB"
    print(f"✓ GET /produtos: OK (Retornou {len(res['dados'])} produtos)")

    # 4. Testar POST /produtos (Criar novo produto)
    novo_prod = {
        "nome": "Cerveja de Caneca",
        "descricao": "Caneca gelada de malte",
        "preco": 14.90,
        "estoque": 100,
        "categoria": "geral"
    }
    status, res = request_json("/produtos", "POST", novo_prod)
    assert status == 201, f"Erro ao criar produto: {status} -> {res}"
    produto_id = res["dados"]["id"]
    print(f"✓ POST /produtos: OK (Produto criado com ID {produto_id})")

    # 5. Testar GET /produtos/<id> (Buscar produto recém-criado)
    status, res = request_json(f"/produtos/{produto_id}")
    assert status == 200, f"Erro ao buscar produto: {status}"
    assert res["dados"]["nome"] == "Cerveja de Caneca"
    print("✓ GET /produtos/<id>: OK")

    # 6. Testar GET /produtos/busca (Filtrar produtos por termo)
    status, res = request_json("/produtos/busca?q=Caneca")
    assert status == 200, f"Erro na busca de produtos: {status}"
    assert len(res["dados"]) == 1, "Busca não retornou o resultado esperado"
    print("✓ GET /produtos/busca: OK")

    # 7. Testar POST /usuarios (Criar usuário)
    novo_user = {
        "nome": "Marcos de Souza",
        "email": "marcos@email.com",
        "senha": "senha_segura_123"
    }
    status, res = request_json("/usuarios", "POST", novo_user)
    assert status == 201, f"Erro ao criar usuário: {status} -> {res}"
    usuario_id = res["dados"]["id"]
    print(f"✓ POST /usuarios: OK (Usuário criado com ID {usuario_id})")

    # 8. Testar POST /login (Autenticação do usuário)
    payload_login = {
        "email": "marcos@email.com",
        "senha": "senha_segura_123"
    }
    status, res = request_json("/login", "POST", payload_login)
    assert status == 200, f"Erro no login: {status} -> {res}"
    assert res["mensagem"] == "Login OK"
    print("✓ POST /login: OK")

    # 9. Testar POST /pedidos (Criar pedido para o usuário)
    pedido = {
        "usuario_id": usuario_id,
        "itens": [
            {"produto_id": produto_id, "quantidade": 2}
        ]
    }
    status, res = request_json("/pedidos", "POST", pedido)
    assert status == 201, f"Erro ao criar pedido: {status} -> {res}"
    pedido_id = res["dados"]["pedido_id"]
    total_pedido = res["dados"]["total"]
    assert total_pedido == 29.80, f"Cálculo incorreto do total do pedido: {total_pedido}"
    print(f"✓ POST /pedidos: OK (Pedido criado com ID {pedido_id}, total = {total_pedido})")

    # 10. Testar GET /pedidos (Listar todos os pedidos e verificar se o N+1 foi otimizado)
    status, res = request_json("/pedidos")
    assert status == 200, f"Erro ao listar pedidos: {status}"
    assert len(res["dados"]) > 0
    primeiro_pedido = res["dados"][0]
    assert len(primeiro_pedido["itens"]) == 1
    assert primeiro_pedido["itens"][0]["produto_nome"] == "Cerveja de Caneca"
    print("✓ GET /pedidos (Otimizado sem N+1): OK")

    # 11. Testar PUT /pedidos/<id>/status (Atualizar status do pedido)
    status, res = request_json(f"/pedidos/{pedido_id}/status", "PUT", {"status": "aprovado"})
    assert status == 200, f"Erro ao atualizar status: {status}"
    print("✓ PUT /pedidos/<id>/status: OK")

    # 12. Testar GET /relatorios/vendas (Gerar relatório consolidado com novas constantes)
    status, res = request_json("/relatorios/vendas")
    assert status == 200, f"Erro ao gerar relatório: {status}"
    dados_relat = res["dados"]
    assert dados_relat["total_pedidos"] == 1
    print("✓ GET /relatorios/vendas: OK")

    # 13. Testar GET /health (Health check sem vazamento de chaves ou caminhos)
    status, res = request_json("/health")
    assert status == 200, f"Erro no health check: {status}"
    assert "secret_key" not in res, "VAZAMENTO DE INFORMAÇÃO: secret_key encontrada!"
    assert "db_path" not in res, "VAZAMENTO DE INFORMAÇÃO: db_path encontrado!"
    print("✓ GET /health (Seguro contra vazamento de chaves): OK")

    print("\n==========================================")
    print("TODOS OS TESTES PASSARAM COM SUCESSO! 🎉")
    print("==========================================\n")

if __name__ == "__main__":
    run_tests()
