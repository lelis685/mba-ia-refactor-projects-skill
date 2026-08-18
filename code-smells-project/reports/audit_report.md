================================
ARCHITECTURE AUDIT REPORT
================================
Project: Loja Virtual API (code-smells-project)
Stack:   Python + Flask (SQLite)
Files:   4 analyzed | ~825 lines of code

## Summary
CRITICAL: 3 | HIGH: 2 | MEDIUM: 2 | LOW: 1

## Findings

### [CRITICAL] SQL Injection / Arbitrary SQL Execution Backdoor
File: app.py:64-84
Description: O endpoint `/admin/query` recebe uma string SQL direta enviada no corpo da requisição JSON do usuário (`dados.get("sql", "")`) e a executa diretamente no banco de dados SQLite sem qualquer verificação de segurança, validação ou parametrização.
Impact: Total comprometimento do banco de dados (Confidencialidade, Integridade e Disponibilidade). Qualquer usuário da API pode ler, modificar ou deletar todas as tabelas da aplicação, incluindo dados de usuários e senhas.
Recommendation: Remover completamente o endpoint `/admin/query` da aplicação ou limitá-lo estritamente a um ambiente isolado de desenvolvimento com autenticação administrativa rígida e consultas controladas por parâmetros.

---

### [CRITICAL] SQL Injection Generalizado por Concatenação de Strings
File: models.py:24-34, 36-44, 46-52, 107-113, 115-124, 169-173, 273-277, 279-293
Description: Quase todas as queries SQL no arquivo `models.py` são montadas utilizando concatenação direta de strings com parâmetros vindos dos controllers (exemplos: `id` em `get_produto_por_id`, `email` e `senha` em `login_usuario`, e campos de busca em `buscar_produtos`).
Impact: Permite que atacantes insiram instruções SQL maliciosas nos inputs da aplicação. No endpoint de login, por exemplo, é possível burlar completamente a autenticação informando uma senha como `' OR '1'='1`.
Recommendation: Substituir todas as concatenações de strings SQL por consultas parametrizadas fornecidas pela biblioteca `sqlite3` (usando os marcadores de posição `?` e passando os argumentos como tupla).

---

### [CRITICAL] Credenciais Hardcoded e Vazamento de Informações Sensíveis
File: app.py:6-7 e controllers.py:284-298
Description: A chave `SECRET_KEY` da aplicação está exposta diretamente no código de `app.py`. Além disso, a rota `/health` gerenciada no controller vaza a chave secreta e caminhos internos do sistema (`db_path`) na resposta pública JSON.
Impact: Atacantes com acesso à chave secreta podem assinar cookies/tokens maliciosos para falsificar sessões e escalar privilégios. Vazamento de detalhes estruturais facilita engenharia reversa e ataques direcionados.
Recommendation: Mover a `SECRET_KEY` para variáveis de ambiente (carregando via arquivo `.env` ou módulo centralizado `config.py`), e remover chaves privadas ou detalhes sensíveis da resposta do endpoint `/health`.

---

### [HIGH] Lógica de Negócio e Notificações Acopladas no Controller
File: controllers.py:214-250
Description: O endpoint de criação de pedidos no controller realiza diretamente o envio de notificações (print simulando envio de e-mail, SMS e Push Notification) acoplado logo após a chamada ao banco de dados.
Impact: Falta de coesão, violação do princípio SRP (Single Responsibility Principle) e baixa testabilidade. Alterações no canal de notificações exigem modificar as rotas e regras de orquestração do pedido.
Recommendation: Isolar o envio de notificações e comunicações externas em serviços especializados ou manipuladores de eventos (Events/Observers), desacoplando a camada de controller.

---

### [HIGH] Duplicação de Código em Tratamento de Erros (Try/Catch)
File: controllers.py:1-298
Description: Praticamente todas as funções expostas em `controllers.py` possuem blocos idênticos de `try/except Exception as e` que apenas imprimem o erro e retornam o `str(e)` no JSON com status 500.
Impact: Violação do princípio DRY (Don't Repeat Yourself), poluição visual do código e exposição de stack traces internos do sistema para o usuário final (vulnerabilidade de Information Disclosure).
Recommendation: Implementar um manipulador de erro global (Global Error Handler) utilizando a diretiva `@app.errorhandler` do Flask para centralizar o tratamento de exceções inesperadas, permitindo limpar os blocos try/catch repetitivos dos controllers.

---

### [MEDIUM] Queries N+1 Ineficientes
File: models.py:161-213 (get_pedidos_usuario e get_todos_pedidos)
Description: Ao listar pedidos, o código executa uma query para obter os pedidos e, para cada pedido retornado, faz loops executando novas queries para obter os itens (`itens_pedido`) e, em seguida, outra query para obter o nome do produto.
Impact: Sobrecarga extrema no banco de dados conforme o número de pedidos e itens cresce, degradando severamente a performance da aplicação (N+1 queries).
Recommendation: Reescrever as consultas usando comandos SQL com `JOIN` (por exemplo, `LEFT JOIN` unindo `pedidos`, `itens_pedido` e `produtos`) para trazer todas as informações estruturadas em uma única query.

---

### [MEDIUM] Validações de Entrada e Lógica de Negócio Acopladas nos Controllers
File: controllers.py:43-61, 98-112
Description: Validações extensas de dados de entrada (como verificar se preços e estoques são negativos, tamanho de strings e pertinência de categorias) são repetidas e executadas diretamente nas funções de controller de produtos.
Impact: Dificulta a reutilização de regras de negócio em outras partes do sistema e polui as funções do controller com lógica de validação redundante.
Recommendation: Mover a validação de dados para schemas dedicados (como validadores ou formulários) ou para a camada de serviço/model, isolando o controller apenas para as tarefas de orquestração e mapeamento HTTP.

---

### [LOW] Uso de Magic Numbers e Nomenclatura Ruim
File: models.py:243-251
Description: O cálculo de faturamento líquido e deduções em `relatorio_vendas` usa números fixos (como `10000`, `0.1`, `5000`, `0.05`, etc.) diretamente no código para determinar descontos, além de variáveis genéricas.
Impact: Reduz a legibilidade do código e dificulta a manutenção caso as regras de negócio ou faixas de desconto mudem no futuro.
Recommendation: Extrair estas regras de cálculo financeiro e faixas de desconto para constantes claras ou encapsulá-las em funções utilitárias ricas de negócio.

================================
Total: 8 findings
================================
