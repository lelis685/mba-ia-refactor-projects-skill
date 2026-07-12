import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "minha-chave-super-secreta-123")
    DATABASE_PATH = os.getenv("DATABASE_PATH", "loja.db")
    DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")
    PORT = int(os.getenv("PORT", 5050))
