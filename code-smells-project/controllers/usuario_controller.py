from models.usuario import UsuarioModel

class UsuarioController:
    @staticmethod
    def list_usuarios():
        return UsuarioModel.get_all()

    @staticmethod
    def get_usuario(usuario_id):
        usuario = UsuarioModel.get_by_id(usuario_id)
        if not usuario:
            raise KeyError("Usuário não encontrado")
        return usuario

    @staticmethod
    def create_usuario(dados):
        if not dados:
            raise ValueError("Dados inválidos")

        nome = dados.get("nome", "")
        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not nome or not email or not senha:
            raise ValueError("Nome, email e senha são obrigatórios")

        return UsuarioModel.create(nome, email, senha)

    @staticmethod
    def login(dados):
        if not dados:
            raise ValueError("Dados inválidos")

        email = dados.get("email", "")
        senha = dados.get("senha", "")

        if not email or not senha:
            raise ValueError("Email e senha são obrigatórios")

        usuario = UsuarioModel.login(email, senha)
        if not usuario:
            # Login inválido lança uma exceção capturada como erro de autenticação (401)
            raise PermissionError("Email ou senha inválidos")

        return usuario
