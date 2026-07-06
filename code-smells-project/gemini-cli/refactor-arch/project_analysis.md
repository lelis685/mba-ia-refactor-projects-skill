# Referência: Análise de Projeto

## Detecção de Linguagem e Framework

- **Python/Flask:**
  - Procure por `requirements.txt` com `Flask` como dependência.
  - Verifique a existência de `app.py` ou arquivos que contenham `from flask import Flask`.
  - A estrutura de rotas `@app.route('/...')` é um forte indicador.
- **Node.js/Express:**
  - Procure por `package.json` com `express` como dependência.
  - Verifique arquivos que contenham `const express = require('express');`.
  - A estrutura de rotas `app.get('/...')`, `app.post('/...')` é um forte indicador.
- **Banco de Dados:**
  - **SQLite:** Procure por `import sqlite3` em Python ou a criação de arquivos `.db`.
  - **PostgreSQL:** Procure por dependências como `psycopg2-binary` (Python) or `pg` (Node.js).
  - **MySQL:** Procure por dependências como `mysql-connector-python` (Python) ou `mysql` (Node.js).

## Mapeamento de Arquitetura

- **Monolítica (sem camadas):**
  - Todo o código está em poucos arquivos (`app.py`, `models.py`, `controllers.py`).
  - Lógica de negócio, acesso a dados (SQL) e roteamento estão misturados.
- **Parcialmente Organizada:**
  - Existem pastas como `models/`, `routes/`, `services/`, `utils/`.
  - A separação de responsabilidades pode não ser rigorosa (ex: queries no controller).
- **MVC (Alvo):**
  - `models/`: Abstração do banco de dados.
  - `views/` ou `routes/`: Definição de endpoints.
  - `controllers/`: Orquestração e lógica de negócio.
  - `app.py` ou `server.js`: Ponto de entrada (composition root).
