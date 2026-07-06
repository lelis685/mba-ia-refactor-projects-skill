from database import get_db

class RelatorioModel:
    # Faixas de desconto e percentuais correspondentes
    LIMITE_DESCONTO_ALTO = 10000.0
    PERCENTUAL_DESCONTO_ALTO = 0.10

    LIMITE_DESCONTO_MEDIO = 5000.0
    PERCENTUAL_DESCONTO_MEDIO = 0.05

    LIMITE_DESCONTO_BAIXO = 1000.0
    PERCENTUAL_DESCONTO_BAIXO = 0.02

    @classmethod
    def calcular_desconto(cls, faturamento):
        if faturamento > cls.LIMITE_DESCONTO_ALTO:
            return faturamento * cls.PERCENTUAL_DESCONTO_ALTO
        elif faturamento > cls.LIMITE_DESCONTO_MEDIO:
            return faturamento * cls.PERCENTUAL_DESCONTO_MEDIO
        elif faturamento > cls.LIMITE_DESCONTO_BAIXO:
            return faturamento * cls.PERCENTUAL_DESCONTO_BAIXO
        return 0.0

    @classmethod
    def obter_relatorio_vendas(cls):
        db = get_db()
        cursor = db.cursor()

        # Obter total de pedidos
        cursor.execute("SELECT COUNT(*) FROM pedidos")
        total_pedidos = cursor.fetchone()[0]

        # Obter faturamento bruto
        cursor.execute("SELECT SUM(total) FROM pedidos")
        faturamento_row = cursor.fetchone()
        faturamento = faturamento_row[0] if faturamento_row and faturamento_row[0] is not None else 0.0

        # Obter contagem por status (pendente, aprovado, cancelado)
        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", ("pendente",))
        pendentes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", ("aprovado",))
        aprovados = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = ?", ("cancelado",))
        cancelados = cursor.fetchone()[0]

        # Calcular desconto e faturamento líquido
        desconto = cls.calcular_desconto(faturamento)
        faturamento_liquido = faturamento - desconto
        ticket_medio = (faturamento / total_pedidos) if total_pedidos > 0 else 0.0

        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento_liquido, 2),
            "pedidos_pendentes": pendentes,
            "pedidos_aprovados": aprovados,
            "pedidos_cancelados": cancelados,
            "ticket_medio": round(ticket_medio, 2)
        }
