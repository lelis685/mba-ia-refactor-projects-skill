from flask import request, jsonify
from models.product_model import ProductModel
from utils.exceptions import ValidationError

class ProductController:
    @staticmethod
    def list_products():
        produtos = ProductModel.get_all()
        return jsonify({"dados": produtos, "sucesso": True}), 200

    @staticmethod
    def get_product(product_id):
        produto = ProductModel.get_by_id(product_id)
        if not produto:
            return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404
        return jsonify({"dados": produto, "sucesso": True}), 200

    @staticmethod
    def create_product():
        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")
        
        nome = dados.get("nome")
        preco = dados.get("preco")
        estoque = dados.get("estoque")
        categoria = dados.get("categoria", "geral")
        descricao = dados.get("descricao", "")

        # Validações
        if nome is None:
            raise ValidationError("Nome é obrigatório")
        if preco is None:
            raise ValidationError("Preço é obrigatório")
        if estoque is None:
            raise ValidationError("Estoque é obrigatório")

        try:
            preco = float(preco)
            estoque = int(estoque)
        except (ValueError, TypeError):
            raise ValidationError("Preço e estoque devem ser numéricos")

        if preco < 0:
            raise ValidationError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValidationError("Estoque não pode ser negativo")
        if len(nome) < 2:
            raise ValidationError("Nome muito curto")
        if len(nome) > 200:
            raise ValidationError("Nome muito longo")

        categorias_validas = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
        if categoria not in categorias_validas:
            raise ValidationError(f"Categoria inválida. Válidas: {categorias_validas}")

        new_id = ProductModel.create(nome, descricao, preco, estoque, categoria)
        return jsonify({"dados": {"id": new_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    @staticmethod
    def update_product(product_id):
        produto_existente = ProductModel.get_by_id(product_id)
        if not produto_existente:
            return jsonify({"erro": "Produto não encontrado"}), 404

        dados = request.get_json()
        if not dados:
            raise ValidationError("Dados inválidos")

        nome = dados.get("nome")
        preco = dados.get("preco")
        estoque = dados.get("estoque")
        categoria = dados.get("categoria", "geral")
        descricao = dados.get("descricao", "")

        if nome is None:
            raise ValidationError("Nome é obrigatório")
        if preco is None:
            raise ValidationError("Preço é obrigatório")
        if estoque is None:
            raise ValidationError("Estoque é obrigatório")

        try:
            preco = float(preco)
            estoque = int(estoque)
        except (ValueError, TypeError):
            raise ValidationError("Preço e estoque devem ser numéricos")

        if preco < 0:
            raise ValidationError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValidationError("Estoque não pode ser negativo")

        ProductModel.update(product_id, nome, descricao, preco, estoque, categoria)
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    @staticmethod
    def delete_product(product_id):
        produto = ProductModel.get_by_id(product_id)
        if not produto:
            return jsonify({"erro": "Produto não encontrado"}), 404

        ProductModel.delete(product_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200

    @staticmethod
    def search_products():
        termo = request.args.get("q", "")
        categoria = request.args.get("categoria", None)
        preco_min = request.args.get("preco_min", None)
        preco_max = request.args.get("preco_max", None)

        if preco_min is not None:
            try:
                preco_min = float(preco_min)
            except ValueError:
                raise ValidationError("preco_min inválido")
        if preco_max is not None:
            try:
                preco_max = float(preco_max)
            except ValueError:
                raise ValidationError("preco_max inválido")

        resultados = ProductModel.search(termo, categoria, preco_min, preco_max)
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
