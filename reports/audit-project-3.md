================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask (SQLAlchemy + SQLite)
Files:   10 analyzed | ~1167 lines of code

## Summary
CRITICAL: 2 | HIGH: 2 | MEDIUM: 2 | LOW: 1

## Findings

### [CRITICAL] Credenciais Hardcoded (Hardcoded Credentials)
File: app.py:13, services/notification_service.py:9-10
Description: A chave secreta do Flask `SECRET_KEY` está definida diretamente no código principal (`'super-secret-key-123'`). Além disso, as credenciais de SMTP e login do serviço de e-mail (`self.email_user` e `self.email_password`) estão declaradas de forma estática no construtor do `NotificationService`.
Impact: Vulnerabilidade de segurança gravíssima. Se o código for enviado para um repositório público, as credenciais e a chave de criptografia de sessões estarão expostas a atores maliciosos.
Recommendation: Mover todas as credenciais para variáveis de ambiente e carregá-las de forma centralizada utilizando um arquivo de configuração (`config.py`) via `os.getenv`.

---

### [HIGH] Lógica de Negócio no Controller/Rota (Business Logic in Routes)
File: routes/task_routes.py:10-310, routes/user_routes.py:10-338, routes/report_routes.py:10-222
Description: Os arquivos de rota contêm toda a lógica de negócio da aplicação, incluindo validação de campos, cálculos complexos para relatórios, tratamento de datas, verificação de concorrência/existência de entidades, e manipulação direta do banco de dados (Querying e Commit/Rollback).
Impact: Acoplamento extremo entre a camada de apresentação (HTTP/Flask) e a camada de negócio/dados. Dificulta a manutenção, impede a reutilização de código e torna testes unitários inviáveis sem simular requisições HTTP completas.
Recommendation: Extrair toda a lógica de negócio, validações complexas e fluxo das rotas para controladores específicos (`controllers/task_controller.py`, `controllers/user_controller.py`, `controllers/category_controller.py` e `controllers/report_controller.py`). As rotas devem apenas mapear endpoints HTTP, delegando o processamento aos controladores correspondentes.

---

### [HIGH] Forte Acoplamento e Baixa Abstração nos Models (Active Record / DA Lack)
File: models/user.py, models/task.py, models/category.py
Description: Os modelos do SQLAlchemy atuam apenas como esquemas de tabelas (anêmicos). A persistência de dados e as queries SQL complexas são executadas diretamente nas rotas usando `db.session.add()`, `db.session.delete()` e query filters específicos.
Impact: Baixa coesão e violação do princípio de responsabilidade única. Se a tecnologia ou biblioteca de banco de dados mudar, será necessário modificar toda a camada de rotas/controladores.
Recommendation: Implementar métodos de persistência ativa e consulta de dados encapsulados diretamente dentro das classes de modelo (ex: `save()`, `delete()`, `get_all()`, `get_by_id()`, `find_by_email()`).

---

### [MEDIUM] Duplicação de Código (DRY - Don't Repeat Yourself)
File: routes/task_routes.py (linhas 20-28, 72-80), routes/user_routes.py (linhas 249-257), routes/report_routes.py (linhas 24-37, 137-147)
Description: A lógica de verificação se uma tarefa está atrasada (`t.due_date < datetime.utcnow()`) e a respectiva formatação de retorno do estado `overdue` estão duplicadas em múltiplos endpoints em rotas distintas.
Impact: Redundância desnecessária. Qualquer alteração ou correção na lógica de atraso (ex: timezone) precisará ser alterada em vários lugares, aumentando o risco de regressões.
Recommendation: Utilizar o método `is_overdue()` que já existe parcialmente no modelo `Task`, aprimorá-lo e expor a propriedade `overdue` de forma automatizada na serialização (`to_dict()`) ou em um helper centralizado.

---

### [MEDIUM] Tratamento de Erros e Logs Misturados (Ad-hoc Exception Handling)
File: routes/task_routes.py, routes/user_routes.py, routes/report_routes.py
Description: Capturas genéricas de exceção (`except Exception as e` ou `except:`) com `db.session.rollback()` manual e chamadas diretas de `print` estão espalhadas por todas as rotas de escrita.
Impact: Código poluído, falta de padronização nas respostas de erro enviadas ao cliente e mensagens de log ad-hoc sem níveis adequados de severidade.
Recommendation: Centralizar o gerenciamento de transações no banco de dados e padronizar o tratamento de exceções com um error handler global do Flask, ou encapsular os tratamentos de erro de escrita diretamente nas operações de banco dos modelos/controladores.

---

### [LOW] Má Organização dos Endpoints / Mistura de Domínios (Category Routes inside Report)
File: routes/report_routes.py:126-222
Description: Os endpoints para CRUD e manipulação da entidade `Category` (`GET /categories`, `POST /categories`, `PUT /categories`, `DELETE /categories`) estão declarados dentro de `routes/report_routes.py`.
Impact: Organização arquitetural confusa e de difícil localização. O domínio de Categorias não deveria estar misturado com o de Relatórios.
Recommendation: Separar os endpoints em um arquivo próprio de rotas `routes/category_routes.py` que aponta para um `controllers/category_controller.py`.

================================
Total: 6 findings
================================