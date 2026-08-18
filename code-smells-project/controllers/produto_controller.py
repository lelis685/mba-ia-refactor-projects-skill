from models.produto import ProdutoModel

class ProdutoController:
    @staticmethod
    def list_produtos():
        return ProdutoModel.get_all()

    @staticmethod
    def get_produto(produto_id):
        produto = ProdutoModel.get_by_id(produto_id)
        if not produto:
            raise KeyError("Produto não encontrado")
        return produto

    @staticmethod
    def create_produto(dados):
        if not dados:
            raise ValueError("Dados inválidos")
        
        # Validando campos obrigatórios
        for campo in ["nome", "preco", "estoque"]:
            if campo not in dados:
                raise ValueError(f"Campo '{campo}' é obrigatório")

        nome = dados["nome"]
        descricao = dados.get("descricao", "")
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")

        # Validações de domínio
        if preco < 0:
            raise ValueError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValueError("Estoque não pode ser negativo")
        if len(nome) < 2:
            raise ValueError("Nome muito curto")
        if len(nome) > 200:
            raise ValueError("Nome muito longo")

        categorias_validas = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
        if categoria not in categorias_validas:
            raise ValueError(f"Categoria inválida. Válidas: {categorias_validas}")

        return ProdutoModel.create(nome, descricao, preco, estoque, categoria)

    @staticmethod
    def update_produto(produto_id, dados):
        # Verifica se o produto existe
        produto_existente = ProdutoModel.get_by_id(produto_id)
        if not produto_existente:
            raise KeyError("Produto não encontrado")

        if not dados:
            raise ValueError("Dados inválidos")
        
        for campo in ["nome", "preco", "estoque"]:
            if campo not in dados:
                raise ValueError(f"Campo '{campo}' é obrigatório")

        nome = dados["nome"]
        descricao = dados.get("descricao", "")
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")

        if preco < 0:
            raise ValueError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValueError("Estoque não pode ser negativo")

        return ProdutoModel.update(produto_id, nome, descricao, preco, estoque, categoria)

    @staticmethod
    def delete_produto(produto_id):
        produto_existente = ProdutoModel.get_by_id(produto_id)
        if not produto_existente:
            raise KeyError("Produto não encontrado")
            
        return ProdutoModel.delete(produto_id)

    @staticmethod
    def search_produtos(termo, categoria=None, preco_min=None, preco_max=None):
        return ProdutoModel.search(termo, categoria, preco_min, preco_max)
