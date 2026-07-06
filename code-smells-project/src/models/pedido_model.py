from database import get_db

class PedidoModel:
    @staticmethod
    def criar(usuario_id, itens):
        db = get_db()
        cursor = db.cursor()

        total = 0

        # Validação inicial e cálculo do total do pedido
        for item in itens:
            cursor.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],))
            produto = cursor.fetchone()
            if produto is None:
                return {"erro": f"Produto {item['produto_id']} não encontrado"}
            if produto["estoque"] < item["quantidade"]:
                return {"erro": f"Estoque insuficiente para {produto['nome']}"}
            total += produto["preco"] * item["quantidade"]

        # Inserir o pedido
        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total)
        )
        pedido_id = cursor.lastrowid

        # Inserir itens e decrementar estoque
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
    def get_por_usuario(usuario_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT p.id as pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
                   ip.produto_id, ip.quantidade, ip.preco_unitario,
                   pr.nome as produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido ip ON p.id = ip.pedido_id
            LEFT JOIN produtos pr ON ip.produto_id = pr.id
            WHERE p.usuario_id = ?
            ORDER BY p.criado_em DESC, p.id DESC
        """, (usuario_id,))
        rows = cursor.fetchall()
        pedidos_dict = {}
        for row in rows:
            pedido_id = row["pedido_id"]
            if pedido_id not in pedidos_dict:
                pedidos_dict[pedido_id] = {
                    "id": pedido_id,
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": []
                }
            if row["produto_id"] is not None:
                pedidos_dict[pedido_id]["itens"].append({
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] if row["produto_nome"] else "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"]
                })
        return list(pedidos_dict.values())

    @staticmethod
    def get_todos():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT p.id as pedido_id, p.usuario_id, p.status, p.total, p.criado_em,
                   ip.produto_id, ip.quantidade, ip.preco_unitario,
                   pr.nome as produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido ip ON p.id = ip.pedido_id
            LEFT JOIN produtos pr ON ip.produto_id = pr.id
            ORDER BY p.criado_em DESC, p.id DESC
        """)
        rows = cursor.fetchall()
        pedidos_dict = {}
        for row in rows:
            pedido_id = row["pedido_id"]
            if pedido_id not in pedidos_dict:
                pedidos_dict[pedido_id] = {
                    "id": pedido_id,
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": []
                }
            if row["produto_id"] is not None:
                pedidos_dict[pedido_id]["itens"].append({
                    "produto_id": row["produto_id"],
                    "produto_nome": row["produto_nome"] if row["produto_nome"] else "Desconhecido",
                    "quantidade": row["quantidade"],
                    "preco_unitario": row["preco_unitario"]
                })
        return list(pedidos_dict.values())

    @staticmethod
    def atualizar_status(pedido_id, novo_status):
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (novo_status, pedido_id)
        )
        db.commit()
        return True
