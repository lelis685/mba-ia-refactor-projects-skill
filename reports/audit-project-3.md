================================
ARCHITECTURE AUDIT REPORT
================================
Project: Task Manager API
Stack:   Python + Flask (SQLAlchemy / SQLite)
Files:   10 analyzed | ~1060 lines of code

## Summary
CRITICAL: 3 | HIGH: 1 | MEDIUM: 3 | LOW: 0

## Findings

### [CRITICAL] Credenciais Hardcoded no Arquivo Principal
File: app.py:13
Description: A chave de segurança utilizada para sessão e encriptação `SECRET_KEY` está exposta diretamente no código de inicialização do Flask com o valor `'super-secret-key-123'`.
Impact: Comprometimento crítico de segurança. Atacantes com acesso ao repositório ou ao código-fonte podem forjar e assinar cookies de sessão e tokens, burlar a autenticação de forma arbitrária e escalar privilégios.
Recommendation: Mover a chave `SECRET_KEY` para um arquivo de configuração centralizado (ex: `config.py`) carregado a partir de variáveis de ambiente usando `.env` e a biblioteca `python-dotenv`.

---

### [CRITICAL] Credenciais de Serviço SMTP Hardcoded
File: services/notification_service.py:8-9
Description: As credenciais de login e senha de produção para o servidor SMTP do Gmail (`email_user = 'taskmanager@gmail.com'` e `email_password = 'senha123'`) estão definidas diretamente no construtor da classe `NotificationService`.
Impact: Comprometimento severo das credenciais da conta de envio SMTP. Caso o código seja publicado no GitHub ou compartilhado, as credenciais podem ser roubadas por bots e utilizadas para o envio de spams, phishing ou ataques direcionados, além do risco de bloqueio da conta de e-mail.
Recommendation: Armazenar as credenciais SMTP no arquivo `.env` e carregá-las dinamicamente no serviço de notificações através de variáveis de ambiente (`os.getenv`).

---

### [CRITICAL] Criptografia de Senhas Insegura com Algoritmo MD5
File: models/user.py:30, 33
Description: A persistência e verificação de senhas de usuários são realizadas através do algoritmo de hash MD5 (`hashlib.md5(...)`) sem qualquer mecanismo de salting.
Impact: Risco severo de comprometimento de dados. O MD5 é um algoritmo criptograficamente quebrado e obsoleto. Hashes MD5 não protegidos com salt são extremamente vulneráveis a ataques de força bruta rápidos e buscas em Rainbow Tables (bancos de dados de hashes pré-computados disponíveis gratuitamente na internet). Caso a base de dados SQLite seja roubada, todas as senhas dos usuários poderão ser facilmente quebradas.
Recommendation: Substituir o hash MD5 por funções de hashing modernas do ecossistema do Flask como as de `werkzeug.security` (usando `generate_password_hash` e `check_password_hash`), que aplicam algoritmos seguros como PBKDF2 ou bcrypt com salting dinâmico de forma nativa e robusta.

---

### [HIGH] Acoplamento e Lógica de Negócio Encriptada nas Rotas
File: routes/user_routes.py:34-84 (create_user), routes/task_routes.py:108-154 (create_task), routes/report_routes.py:11-85 (summary_report)
Description: As rotas contêm lógica de negócio pesada, validações de input complexas (como expressões regulares de e-mail, checagem de tamanho de caracteres, tratamento e conversão manual de datas, regras de verificação de permissão e geração de relatórios estatísticos complexos) misturadas diretamente com o recebimento e devolução de dados HTTP.
Impact: Violação frontal do Single Responsibility Principle (SRP) e alta rigidez do código. Dificulta drasticamente a manutenção e impede a implementação de testes unitários isolados, já que a lógica de negócio está acoplada ao contexto de rotas e requisições HTTP do Flask.
Recommendation: Extrair a lógica de negócio das rotas para controladores (`controllers`) independentes e/ou serviços de domínio, deixando as rotas atuando unicamente como mapeamento de endpoints e interfaces de entrada/saída HTTP.

---

### [MEDIUM] Duplicação de Código em Validação de Vencimento (Violação do DRY)
File: routes/task_routes.py:27-36 (get_tasks), routes/task_routes.py:73-82 (get_task), routes/user_routes.py:171-180 (get_user_tasks), routes/report_routes.py:29-41 (summary_report), routes/report_routes.py:129-133 (user_report)
Description: A lógica para determinar se uma tarefa está atrasada comparando `due_date` com a data atual e checando o status atual da tarefa está repetida inline em pelo menos 5 arquivos de rotas distintos, ignorando por completo a existência do método de conveniência `is_overdue()` já implementado e disponível no modelo de dados `Task` (`models/task.py:48-59`).
Impact: Redundância de código e alta fragilidade à manutenção (violação do princípio DRY). Caso as regras que definem o atraso de uma tarefa sofram alterações futuramente, será preciso rastrear e alterar de forma idêntica todas as cópias inline desse comportamento, elevando expressivamente as chances de introduzir regressões e inconsistências.
Recommendation: Eliminar toda a lógica redundante inline substituindo-a pela chamada ao método unificado `t.is_overdue()` fornecido pelo próprio modelo `Task`.

---

### [MEDIUM] Queries Ineficientes em Listagem (Problema de Queries N+1)
File: routes/task_routes.py:11-62 (get_tasks)
Description: Ao listar todas as tarefas no endpoint `GET /tasks`, a rota executa um loop que, para cada registro de tarefa recuperado, faz duas novas requisições síncronas individuais de banco de dados para obter o nome do usuário (`User.query.get(t.user_id)`) e o nome da categoria associada (`Category.query.get(t.category_id)`).
Impact: Se o banco de dados crescer e passar a conter 100 tarefas cadastradas, a listagem efetuará incríveis 201 consultas no banco de dados para responder a uma única requisição. Esse overhead degrada drasticamente a performance de rede e de processamento da aplicação, além de sobrecarregar o SQLite.
Recommendation: Usar carregamento otimizado com a instrução `joinedload` do SQLAlchemy no endpoint de listagem (ex: `Task.query.options(db.joinedload(Task.user), db.joinedload(Task.category)).all()`), trazendo todos os relacionamentos em um único join SQL eficiente.

---

### [MEDIUM] Captura e Silenciamento de Erros Genéricos e Falta de Logging
File: routes/task_routes.py:61-62, routes/task_routes.py:228-229, routes/user_routes.py:113-115
Description: A aplicação utiliza blocos `except Exception as e:` ou `except:` vazios em diversos fluxos de criação, atualização e exclusão, retornando apenas mensagens de erro genéricas de API como `{"error": "Erro interno"}` sem registrar a pilha completa do erro (stack trace) no console ou em arquivos de log.
Impact: Mascaramento de falhas sistêmicas críticas. Quando ocorre uma pane em produção, o erro é engolido silenciosamente pelas cláusulas genéricas, tornando impossível para a equipe de desenvolvimento identificar a causa raiz, a linha do erro ou depurar o comportamento da aplicação.
Recommendation: Implementar um Error Handler centralizado no `app.py` do Flask para capturar exceções não tratadas, permitindo registrar o stack trace com um logger (ou `traceback.print_exc()`) e retornar respostas HTTP uniformes. Remover blocos try-except redundantes e que silenciam exceções nas rotas.

================================
Total: 7 findings
================================
