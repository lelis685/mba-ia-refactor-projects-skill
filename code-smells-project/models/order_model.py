from database import get_db

class OrderModel:
    # Constantes para descontos de faturamento (evita Magic Numbers)
    THRESHOLD_ALTO = 10000.0
    PERCENT_ALTO = 0.10
    THRESHOLD_MEDIO = 5000.0
    PERCENT_MEDIO = 0.05
    THRESHOLD_BAIXO = 1000.0
    PERCENT_BAIXO = 0.02

    @classmethod
    def get_all(cls):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                p.id as pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
                i.produto_id, i.quantidade, i.preco_unitario,
                pr.nome as produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido i ON p.id = i.pedido_id
            LEFT JOIN produtos pr ON i.produto_id = pr.id
            ORDER BY p.id ASC
        """)
        rows = cursor.fetchall()
        
        pedidos_dict = {}
        for row in rows:
            p_id = row["pedido_id"]
            if p_id not in pedidos_dict:
                pedidos_dict[p_id] = {
                    "id": p_id,
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": []
                }
            
            if row["produto_id"] is not None:
                pedidos_dict[p_id]["itens"].append({
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] if row["produto_nome"] else "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"]
                })
                
        return list(pedidos_dict.values())

    @classmethod
    def get_by_user_id(cls, usuario_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                p.id as pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
                i.produto_id, i.quantidade, i.preco_unitario,
                pr.nome as produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido i ON p.id = i.pedido_id
            LEFT JOIN produtos pr ON i.produto_id = pr.id
            WHERE p.usuario_id = ?
            ORDER BY p.id ASC
        """, (usuario_id,))
        rows = cursor.fetchall()
        
        pedidos_dict = {}
        for row in rows:
            p_id = row["pedido_id"]
            if p_id not in pedidos_dict:
                pedidos_dict[p_id] = {
                    "id": p_id,
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": []
                }
            
            if row["produto_id"] is not None:
                pedidos_dict[p_id]["itens"].append({
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] if row["produto_nome"] else "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"]
                })
                
        return list(pedidos_dict.values())

    @classmethod
    def create(cls, usuario_id, itens):
        db = get_db()
        cursor = db.cursor()

        total = 0
        # Validar e calcular total
        for item in itens:
            cursor.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],))
            produto = cursor.fetchone()
            if produto is None:
                return {"erro": f"Produto {item['produto_id']} não encontrado"}
            if produto["estoque"] < item["quantidade"]:
                return {"erro": f"Estoque insuficiente para {produto['nome']}"}
            total += (produto["preco"] * item["quantidade"])

        # Inserir pedido
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total)
        )
        pedido_id = cursor.lastrowid

        # Inserir itens e atualizar estoque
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

    @classmethod
    def update_status(cls, pedido_id, novo_status):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (novo_status, pedido_id)
        )
        db.commit()
        return True

    @classmethod
    def get_sales_report(cls):
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM pedidos")
        total_pedidos = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(total) FROM pedidos")
        faturamento_row = cursor.fetchone()
        faturamento = faturamento_row[0] if faturamento_row and faturamento_row[0] is not None else 0

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'")
        pendentes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'")
        aprovados = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'")
        cancelados = cursor.fetchone()[0]

        # Calcular desconto baseado em constantes limpas
        desconto = 0.0
        if faturamento > cls.THRESHOLD_ALTO:
            desconto = faturamento * cls.PERCENT_ALTO
        elif faturamento > cls.THRESHOLD_MEDIO:
            desconto = faturamento * cls.PERCENT_MEDIO
        elif faturamento > cls.THRESHOLD_BAIXO:
            desconto = faturamento * cls.PERCENT_BAIXO

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0
        }
