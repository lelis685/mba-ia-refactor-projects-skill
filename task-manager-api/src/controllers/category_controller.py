from models.category import Category
from models.task import Task
from utils.exceptions import APIError

class CategoryController:
    @staticmethod
    def get_categories():
        categories = Category.get_all()
        result = []
        for c in categories:
            cat_data = c.to_dict()
            cat_data['task_count'] = Task.query.filter_by(category_id=c.id).count()
            result.append(cat_data)
        return result

    @staticmethod
    def create_category(data):
        if not data:
            raise APIError('Dados inválidos', 400)

        name = data.get('name')
        if not name:
            raise APIError('Nome é obrigatório', 400)

        category = Category()
        category.name = name
        category.description = data.get('description', '')
        category.color = data.get('color', '#000000')
        category.save()
        return category.to_dict()

    @staticmethod
    def update_category(cat_id, data):
        cat = Category.get_by_id(cat_id)
        if not cat:
            raise APIError('Categoria não encontrada', 404)

        if not data:
            raise APIError('Dados inválidos', 400)

        if 'name' in data:
            cat.name = data['name']
        if 'description' in data:
            cat.description = data['description']
        if 'color' in data:
            cat.color = data['color']

        cat.save()
        return cat.to_dict()

    @staticmethod
    def delete_category(cat_id):
        cat = Category.get_by_id(cat_id)
        if not cat:
            raise APIError('Categoria não encontrada', 404)

        cat.delete()
        return {'message': 'Categoria deletada'}
