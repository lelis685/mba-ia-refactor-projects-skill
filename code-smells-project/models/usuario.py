from database import get_db

class UsuarioModel:
    @staticmethod
    def get_all():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM usuarios")
        rows = cursor.fetchall()
        result = []
        for row in rows:
            result.append({
                "id": row["id"],
                "nome": row["nome"],
                "email": row["email"],
                "senha": row["senha"],
                "tipo": row["tipo"],
                "criado_em": row["criado_em"]
            })
        return result

    @staticmethod
    def get_by_id(id):
        db = get_db()
        cursor = db.cursor()
        # Prevenindo SQL Injection usando query parametrizada
        cursor.execute("SELECT * FROM usuarios WHERE id = ?", (id,))
        row = cursor.fetchone()
        if row:
            return {
                "id": row["id"],
                "nome": row["nome"],
                "email": row["email"],
                "senha": row["senha"],
                "tipo": row["tipo"],
                "criado_em": row["criado_em"]
            }
        return None

    @staticmethod
    def login(email, senha):
        db = get_db()
        cursor = db.cursor()
        # Prevenindo SQL Injection usando query parametrizada
        cursor.execute(
            "SELECT * FROM usuarios WHERE email = ? AND senha = ?",
            (email, senha)
        )
        row = cursor.fetchone()
        if row:
            return {
                "id": row["id"],
                "nome": row["nome"],
                "email": row["email"],
                "tipo": row["tipo"]
            }
        return None

    @staticmethod
    def create(nome, email, senha, tipo="cliente"):
        db = get_db()
        cursor = db.cursor()
        # Prevenindo SQL Injection usando query parametrizada
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha, tipo)
        )
        db.commit()
        return cursor.lastrowid
