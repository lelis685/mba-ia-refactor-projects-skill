================================
ARCHITECTURE AUDIT REPORT
================================
Project: Frankenstein LMS (desafio-arquitetura-ia-boilerplate)
Stack:   Node.js + Express + SQLite3
Files:   3 analyzed | ~195 lines of code

## Summary
CRITICAL: 2 | HIGH: 2 | MEDIUM: 1 | LOW: 2

## Findings

### [CRITICAL] Credenciais Hardcoded
File: src/utils.js:1-7
Description: Configurações sensíveis de produção como chaves de gateway de pagamento (`paymentGatewayKey`), senhas de banco de dados (`dbPass`), e credenciais SMTP (`smtpUser`) estão escritas diretamente em uma constante compartilhada no código fonte.
Impact: Risco severo de segurança. Se o código for comitado em um repositório público ou compartilhado, chaves privadas e credenciais serão vazadas, permitindo acessos e ações maliciosas.
Recommendation: Mover todas as credenciais sensíveis para variáveis de ambiente `.env` utilizando a biblioteca `dotenv`. Criar uma classe ou módulo de configuração que centraliza o carregamento dessas variáveis com valores padrão seguros para desenvolvimento local.

### [CRITICAL] God Class / God Method
File: src/AppManager.js:1-156
Description: A classe `AppManager` concentra múltiplas responsabilidades não correlacionadas: inicialização do banco de dados na memória (`sqlite3.Database(':memory:')`), definição de esquemas DDL de tabelas (`initDb`), inserção de dados estáticos para testes (seeding), declaração de rotas Express (`setupRoutes`), execução direta de queries SQL e lógica de negócios complexas. Além disso, as rotas utilizam callbacks aninhados profundos (Callback Hell).
Impact: Extrema dificuldade em manter, evoluir ou realizar testes de unidade. Qualquer alteração em banco de dados ou estrutura de rotas afeta a aplicação inteira. Violação flagrante do Princípio de Responsabilidade Única (SRP).
Recommendation: Desmembrar a classe `AppManager` no padrão arquitetural MVC. Criar arquivos especializados de rotas, controladores e modelos que se comuniquem por meio de interfaces/injeção de dependência limpas.

### [HIGH] Lógica de Negócio e Persistência Acopladas nas Rotas
File: src/AppManager.js:40-101
Description: O manipulador da rota `/api/checkout` executa lógica de validação de payload, regras de negócio para criação ou reutilização de usuário, processamento simulado de pagamentos (validação de número do cartão de crédito), criação sequencial de registros de matrículas e pagamentos no banco de dados SQLite, geração de logs de auditoria e manipulação de cache global.
Impact: Impossibilidade de reutilizar a lógica de checkout ou de pagamento em outros contextos (ex: CLI, tarefas agendadas, testes automatizados) sem inicializar um servidor Express inteiro.
Recommendation: Extrair a lógica do checkout para um controlador dedicado (`CheckoutController`) e um serviço/modelo de dados. O roteador Express deve ser responsável apenas pelo tratamento de requisições e respostas HTTP.

### [HIGH] Consultas SQL Diretas nas Rotas (Ausência de Data Access)
File: src/AppManager.js:40-153
Description: Chamadas SQL diretas (`db.get`, `db.run`, `db.all`) estão espalhadas por toda a implementação das rotas Express em `AppManager.js`.
Impact: Dificuldade para alterar a tecnologia de banco de dados (por exemplo, migrar de SQLite para PostgreSQL), pois o código das rotas conhece os detalhes específicos da tecnologia de armazenamento e comandos SQL.
Recommendation: Implementar a camada Model (`models/`) que encapsula todas as queries SQL específicas de cada entidade (`User`, `Course`, `Enrollment`, `Payment`, `AuditLog`), expondo métodos assíncronos limpos para os controladores.

### [MEDIUM] Problema de Query N+1 (Baixa Performance)
File: src/AppManager.js:103-144
Description: Na rota `/api/admin/financial-report`, a aplicação recupera todos os cursos com `SELECT * FROM courses`. Em seguida, faz um loop sobre cada curso e para cada um deles dispara uma consulta assíncrona `SELECT * FROM enrollments WHERE course_id = ?`. Dentro desse segundo nível de loop, para cada matrícula encontrada, são disparadas mais duas consultas individuais ao banco: uma em `users` (`SELECT name, email FROM users WHERE id = ?`) e outra em `payments` (`SELECT amount, status FROM payments WHERE enrollment_id = ?`).
Impact: Degradabilidade severa da performance conforme a base de dados cresce. Para `C` cursos e `M` matrículas por curso, a aplicação fará `1 + C + 2*(C*M)` consultas individuais ao banco.
Recommendation: Substituir os loops aninhados com múltiplas queries por uma única consulta SQL utilizando cláusulas `JOIN` (`LEFT JOIN`) agregando as tabelas `courses`, `enrollments`, `users` e `payments`, consolidando a coleta dos dados em uma única viagem ao banco de dados.

### [LOW] Nomenclatura Ruim e Variáveis Misteriosas
File: src/AppManager.js:41-45
Description: Uso de nomes de variáveis curtos e pouco descritivos como `u`, `e`, `p`, `cid` e `cc` no payload do checkout.
Impact: Redução significativa na legibilidade do código, exigindo esforço extra para decifrar a intenção original.
Recommendation: Substituir as abreviações por nomes claros e padronizados: `username`, `email`, `password`, `courseId` e `creditCard`.

### [LOW] Magic Numbers / Lógica "Magic String" para Cartões de Crédito
File: src/AppManager.js:52
Description: A simulação de sucesso no gateway de pagamento depende de uma condição mágica: se o número do cartão começa com o caractere "4" (`cc.startsWith("4")`), o pagamento é considerado pago (`PAID`), caso contrário, é recusado (`DENIED`).
Impact: Lógica de negócio obscura e frágil hardcoded diretamente em uma verificação condicional sem documentação clara.
Recommendation: Isolar a simulação de pagamento em uma classe ou serviço específico (`PaymentService` ou `PaymentGateway`), onde regras de validação ou simulações fiquem claras e separadas do fluxo de banco de dados.

================================
Total: 7 findings
================================
