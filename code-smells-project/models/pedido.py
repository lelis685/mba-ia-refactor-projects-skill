from database import get_db

# Constantes para evitar Magic Numbers nas faixas de desconto
LIMITE_FATORAMENTO_ALTO = 10000.0
DESCONTO_ALTO = 0.10

LIMITE_FATORAMENTO_MEDIO = 5000.0
DESCONTO_MEDIO = 0.05

LIMITE_FATORAMENTO_BAIXO = 1000.0
DESCONTO_BAIXO = 0.02

class PedidoModel:
    @staticmethod
    def create(usuario_id, itens):
        db = get_db()
        cursor = db.cursor()

        total = 0.0

        # Validando estoque e calculando o total com queries parametrizadas
        for item in itens:
            cursor.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],))
            produto = cursor.fetchone()
            if produto is None:
                return {"erro": f"Produto {item['produto_id']} não encontrado"}
            if produto["estoque"] < item["quantidade"]:
                return {"erro": f"Estoque insuficiente para {produto['nome']}"}
            total += produto["preco"] * item["quantidade"]

        # Inserindo o pedido
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total)
        )
        pedido_id = cursor.lastrowid

        # Inserindo os itens do pedido e atualizando estoque
        for item in itens:
            cursor.execute("SELECT preco FROM produtos WHERE id = ?", (item["produto_id"],))
            produto = cursor.fetchone()
            
            cursor.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"])
            )

            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"])
            )

        db.commit()
        return {"pedido_id": pedido_id, "total": total}

    @staticmethod
    def get_by_user(usuario_id):
        db = get_db()
        
        # 1. Obter todos os pedidos do usuário (Query 1)
        cursor = db.cursor()
        cursor.execute("SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,))
        rows = cursor.fetchall()
        
        if not rows:
            return []
            
        pedidos_list = []
        pedido_ids = []
        for row in rows:
            pedido = {
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": []
            }
            pedidos_list.append(pedido)
            pedido_ids.append(row["id"])

        # 2. Obter TODOS os itens de uma vez com os nomes dos produtos usando JOIN (Query 2)
        # Isso resolve completamente o problema de consultas N+1
        cursor2 = db.cursor()
        placeholders = ",".join("?" for _ in pedido_ids)
        query = f"""
            SELECT ip.pedido_id, ip.produto_id, p.nome AS produto_nome, ip.quantidade, ip.preco_unitario
            FROM itens_pedido ip
            LEFT JOIN produtos p ON ip.produto_id = p.id
            WHERE ip.pedido_id IN ({placeholders})
        """
        cursor2.execute(query, tuple(pedido_ids))
        itens_rows = cursor2.fetchall()

        # Agrupar itens por pedido_id
        itens_por_pedido = {}
        for item in itens_rows:
            p_id = item["pedido_id"]
            if p_id not in itens_por_pedido:
                itens_por_pedido[p_id] = []
            itens_por_pedido[p_id].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"] if item["produto_nome"] else "Desconhecido",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"]
            })

        # Associar os itens aos respectivos pedidos
        for pedido in pedidos_list:
            pedido["itens"] = itens_por_pedido.get(pedido["id"], [])

        return pedidos_list

    @staticmethod
    def get_all():
        db = get_db()
        
        # 1. Obter todos os pedidos (Query 1)
        cursor = db.cursor()
        cursor.execute("SELECT * FROM pedidos")
        rows = cursor.fetchall()
        
        if not rows:
            return []
            
        pedidos_list = []
        pedido_ids = []
        for row in rows:
            pedido = {
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": []
            }
            pedidos_list.append(pedido)
            pedido_ids.append(row["id"])

        # 2. Obter todos os itens usando JOIN (Query 2) - Solução do N+1 Queries
        cursor2 = db.cursor()
        placeholders = ",".join("?" for _ in pedido_ids)
        query = f"""
            SELECT ip.pedido_id, ip.produto_id, p.nome AS produto_nome, ip.quantidade, ip.preco_unitario
            FROM itens_pedido ip
            LEFT JOIN produtos p ON ip.produto_id = p.id
            WHERE ip.pedido_id IN ({placeholders})
        """
        cursor2.execute(query, tuple(pedido_ids))
        itens_rows = cursor2.fetchall()

        # Agrupar itens por pedido_id
        itens_por_pedido = {}
        for item in itens_rows:
            p_id = item["pedido_id"]
            if p_id not in itens_por_pedido:
                itens_por_pedido[p_id] = []
            itens_por_pedido[p_id].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"] if item["produto_nome"] else "Desconhecido",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"]
            })

        # Associar itens
        for pedido in pedidos_list:
            pedido["itens"] = itens_por_pedido.get(pedido["id"], [])

        return pedidos_list

    @staticmethod
    def update_status(pedido_id, novo_status):
        db = get_db()
        cursor = db.cursor()
        # Query parametrizada
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (novo_status, pedido_id)
        )
        db.commit()
        return True

    @staticmethod
    def get_sales_report():
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM pedidos")
        total_pedidos = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(total) FROM pedidos")
        faturamento_bruto = cursor.fetchone()[0]
        if faturamento_bruto is None:
            faturamento_bruto = 0.0

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'")
        pendentes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'")
        aprovados = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'")
        cancelados = cursor.fetchone()[0]

        # Utilizando as constantes nomeadas em vez de Magic Numbers
        desconto = 0.0
        if faturamento_bruto > LIMITE_FATORAMENTO_ALTO:
            desconto = faturamento_bruto * DESCONTO_ALTO
        elif faturamento_bruto > LIMITE_FATORAMENTO_MEDIO:
            desconto = faturamento_bruto * DESCONTO_MEDIO
        elif faturamento_bruto > LIMITE_FATORAMENTO_BAIXO:
            desconto = faturamento_bruto * DESCONTO_BAIXO

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento_bruto, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento_bruto - desconto, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(faturamento_bruto / total_pedidos, 2) if total_pedidos > 0 else 0.0
        }
