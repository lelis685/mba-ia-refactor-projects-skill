class NotificationService:
    @staticmethod
    def notify_order_creation(pedido_id, usuario_id):
        # Desacoplamento da simulação de canais de notificação externa
        print(f"ENVIANDO EMAIL: Pedido {pedido_id} criado para usuario {usuario_id}")
        print("ENVIANDO SMS: Seu pedido foi recebido!")
        print("ENVIANDO PUSH: Novo pedido recebido pelo sistema")

    @staticmethod
    def notify_order_status_change(pedido_id, novo_status):
        if novo_status == "aprovado":
            print(f"NOTIFICAÇÃO: Pedido {pedido_id} foi aprovado! Preparar envio.")
        elif novo_status == "cancelado":
            print(f"NOTIFICAÇÃO: Pedido {pedido_id} cancelado. Devolver estoque.")
