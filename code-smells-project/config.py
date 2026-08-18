import os

# Extração direta e limpa do ambiente, sem fallbacks/valores padrão para segurança de credenciais
SECRET_KEY = os.getenv("SECRET_KEY")
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")
DATABASE_PATH = os.getenv("DATABASE_PATH", "loja.db")
