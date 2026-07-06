import os

SECRET_KEY = os.getenv("SECRET_KEY", "minha-chave-super-secreta-123")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
DATABASE_PATH = os.getenv("DATABASE_PATH", "loja.db")
PORT = int(os.getenv("PORT", 5050))
HOST = os.getenv("HOST", "0.0.0.0")
