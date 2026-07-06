from flask import request, jsonify
from models.produto_model import ProdutoModel

class ProdutoController:
    CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]

    @classmethod
    def validar_dados_produto(cls, dados):
        if not dados:
            return "Dados inválidos"
        if "nome" not in dados:
            return "Nome é obrigatório"
        if "preco" not in dados:
            return "Preço é obrigatório"
        if "estoque" not in dados:
            return "Estoque é obrigatório"

        nome = dados["nome"]
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")

        if preco < 0:
            return "Preço não pode ser negativo"
        if estoque < 0:
            return "Estoque não pode ser negativo"
        if len(nome) < 2:
            return "Nome muito curto"
        if len(nome) > 200:
            return "Nome muito longo"
        if categoria not in cls.CATEGORIAS_VALIDAS:
            return f"Categoria inválida. Válidas: {cls.CATEGORIAS_VALIDAS}"

        return None

    @classmethod
    def listar(cls):
        produtos = ProdutoModel.get_todos()
        print(f"Listando {len(produtos)} produtos")
        return jsonify({"dados": produtos, "sucesso": True}), 200

    @classmethod
    def buscar_por_id(cls, id):
        produto = ProdutoModel.get_por_id(id)
        if produto:
            return jsonify({"dados": produto, "sucesso": True}), 200
        return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404

    @classmethod
    def criar(cls):
        dados = request.get_json()
        erro_validacao = cls.validar_dados_produto(dados)
        if erro_validacao:
            return jsonify({"erro": erro_validacao}), 400

        nome = dados["nome"]
        descricao = dados.get("descricao", "")
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")

        novo_id = ProdutoModel.criar(nome, descricao, preco, estoque, categoria)
        print(f"Produto criado com ID: {novo_id}")
        return jsonify({"dados": {"id": novo_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    @classmethod
    def atualizar(cls, id):
        produto_existente = ProdutoModel.get_por_id(id)
        if not produto_existente:
            return jsonify({"erro": "Produto não encontrado"}), 404

        dados = request.get_json()
        erro_validacao = cls.validar_dados_produto(dados)
        if erro_validacao:
            return jsonify({"erro": erro_validacao}), 400

        nome = dados["nome"]
        descricao = dados.get("descricao", "")
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")

        ProdutoModel.atualizar(id, nome, descricao, preco, estoque, categoria)
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    @classmethod
    def deletar(cls, id):
        produto = ProdutoModel.get_por_id(id)
        if not produto:
            return jsonify({"erro": "Produto não encontrado"}), 404

        ProdutoModel.deletar(id)
        print(f"Produto {id} deletado")
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

    @classmethod
    def buscar(cls):
        termo = request.args.get("q", "")
        categoria = request.args.get("categoria", None)
        preco_min = request.args.get("preco_min", None)
        preco_max = request.args.get("preco_max", None)

        if preco_min:
            preco_min = float(preco_min)
        if preco_max:
            preco_max = float(preco_max)

        resultados = ProdutoModel.buscar(termo, categoria, preco_min, preco_max)
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
