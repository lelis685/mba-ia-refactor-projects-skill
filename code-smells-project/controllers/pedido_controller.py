from models.pedido import PedidoModel
from services.notification_service import NotificationService

class PedidoController:
    @staticmethod
    def create_pedido(dados):
        if not dados:
            raise ValueError("Dados inválidos")

        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])

        if not usuario_id:
            raise ValueError("Usuario ID é obrigatório")
        if not itens or len(itens) == 0:
            raise ValueError("Pedido deve ter pelo menos 1 item")

        resultado = PedidoModel.create(usuario_id, itens)

        # Se houver erro de validação/estoque retornado pelo model
        if "erro" in resultado:
            raise ValueError(resultado["erro"])

        # Notificações desacopladas via NotificationService
        NotificationService.notify_order_creation(resultado["pedido_id"], usuario_id)

        return resultado

    @staticmethod
    def list_pedidos_usuario(usuario_id):
        return PedidoModel.get_by_user(usuario_id)

    @staticmethod
    def list_all_pedidos():
        return PedidoModel.get_all()

    @staticmethod
    def update_status_pedido(pedido_id, dados):
        if not dados:
            raise ValueError("Dados inválidos")
            
        novo_status = dados.get("status", "")
        status_validos = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]
        
        if novo_status not in status_validos:
            raise ValueError(f"Status inválido. Permitidos: {status_validos}")

        PedidoModel.update_status(pedido_id, novo_status)

        # Notificações desacopladas
        NotificationService.notify_order_status_change(pedido_id, novo_status)

        return True

    @staticmethod
    def get_sales_report():
        return PedidoModel.get_sales_report()
