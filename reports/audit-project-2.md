================================
ARCHITECTURE AUDIT REPORT
================================
Project: Frankenstein LMS API
Stack:   Node.js + Express (SQLite)
Files:   3 analyzed | ~250 lines of code

## Summary
CRITICAL: 2 | HIGH: 2 | MEDIUM: 2 | LOW: 1

## Findings

### [CRITICAL] Credenciais Hardcoded e Chaves Expostas no Código
File: src/utils.js:1-7
Description: O arquivo de utilitários expõe diretamente credenciais sensíveis e chaves de produção em um objeto de configuração estático (`dbUser`, `dbPass`, `paymentGatewayKey`).
Impact: Comprometimento crítico de segurança. Se o código for hospedado em repositório público ou acessado por terceiros, chaves do gateway de pagamento (`paymentGatewayKey`) e credenciais de banco de dados estarão expostas a vazamentos e uso malicioso.
Recommendation: Mover todas as configurações sensíveis para variáveis de ambiente (utilizando `process.env` e uma biblioteca como `dotenv`), mantendo apenas um arquivo `.env.example` sem valores reais sob controle de versão.

---

### [CRITICAL] Criptografia Fraca e Insegura para Senhas de Usuários
File: src/utils.js:14-21 (consumido em src/AppManager.js:84)
Description: A função `badCrypto` implementa um algoritmo de hash customizado fraco e ineficiente, que realiza concatenação de partes de strings Base64 em um loop arbitrário de 10.000 iterações para depois truncar o resultado em 10 caracteres.
Impact: Vulnerabilidade severa à quebra de hashes e colisões. Hashes curtos de 10 caracteres baseados em Base64 simples são extremamente fáceis de serem decifrados ou sofrerem ataques de dicionário e rainbow tables.
Recommendation: Utilizar bibliotecas robustas e amplamente aceitas pela indústria para hash de senhas, como `bcrypt` ou o módulo nativo `crypto` do Node.js com algoritmos de hash seguros (como PBKDF2 ou scrypt).

---

### [HIGH] Acoplamento Extremo e Violação de Arquitetura (Sem Separação de Camadas)
File: src/AppManager.js:31-182
Description: Toda a lógica de roteamento Express, orquestração de requisições, regras de negócio (fluxo de pagamento, criação de usuário, associação de matrículas) e queries SQL diretas ao SQLite estão centralizadas em um único arquivo (`AppManager.js`) de forma inline.
Impact: Baixa manutenibilidade, alta dificuldade para implementar testes unitários e acoplamento rígido ao SQLite. Modificar qualquer regra de negócio ou banco de dados exige alterar o arquivo que lida com o protocolo HTTP.
Recommendation: Reestruturar o projeto utilizando o padrão arquitetural MVC/Clean Architecture. Separar o projeto em camadas bem definidas: rotas (`routes`), controladores (`controllers`), e modelos/repositórios (`models`), isolando a lógica de negócio das rotas HTTP e do driver do banco de dados.

---

### [HIGH] Tratamento de Erros Inexistente ou Genérico e Falta de Transações
File: src/AppManager.js:31-182
Description: As rotas assíncronas do banco de dados tratam falhas de forma muito superficial, retornando apenas mensagens de texto simples de erro (ex: `"Erro DB"`, `"Erro Matrícula"`, `"Erro Pagamento"`) sem logging adequado de stack traces. Na deleção de usuário (`DELETE /api/users/:id`), nem mesmo o erro é verificado. Além disso, operações encadeadas no checkout (matrícula, pagamento, logs) são feitas individualmente sem o uso de transações bancárias.
Impact: Risco de inconsistência de dados (ex: criar matrícula mas falhar ao salvar pagamento, deixando o estado inconsistente) e dificuldade extrema para debugar erros em ambiente de produção, além de vazamento de falhas brutas.
Recommendation: Implementar um middleware centralizado para tratamento de exceções no Express. Utilizar transações do SQLite (`BEGIN TRANSACTION`, `COMMIT`, `ROLLBACK`) para garantir atomicidade em operações compostas do checkout, e capturar/registrar erros detalhadamente no console.

---

### [MEDIUM] Queries N+1 Ineficientes no Relatório Financeiro
File: src/AppManager.js:103-171
Description: O endpoint `/api/admin/financial-report` realiza uma busca por todos os cursos e, para cada curso encontrado, faz uma busca por todas as matrículas correspondentes. Em seguida, para cada matrícula, realiza mais duas queries individuais (uma para buscar os dados do usuário e outra para buscar dados de pagamentos). Isso resulta em um problema clássico de N+1+2M queries de banco de dados.
Impact: Degradação severa de performance e sobrecarga do banco de dados sob carga moderada de dados.
Recommendation: Substituir o encadeamento de consultas assíncronas por uma única query SQL otimizada utilizando `JOIN` (ex: unir `courses`, `enrollments`, `users` e `payments` usando `LEFT JOIN`), consolidando os dados estruturados diretamente no banco de dados.

---

### [MEDIUM] Falta de Integridade Referencial (Registros Órfãos na Deleção)
File: src/AppManager.js:174-180
Description: Ao deletar um usuário no endpoint `DELETE /api/users/:id`, o registro correspondente é removido da tabela `users`, porém os registros de matrículas (`enrollments`) e pagamentos (`payments`) associados continuam existindo no banco de dados, apontando para um ID de usuário inexistente.
Impact: Corrupção lógica da integridade referencial do banco de dados, gerando bugs ao carregar relatórios e inconsistências no faturamento do sistema.
Recommendation: Ativar as constraints de Foreign Key no SQLite (`PRAGMA foreign_keys = ON;`) e configurar cláusulas de `ON DELETE CASCADE` nas tabelas relacionadas, ou garantir que a deleção remova de forma transacional todas as dependências associadas ao usuário.

---

### [LOW] Variáveis Criptográficas Curtas, Magic Numbers e Estado Global Inutilizado
File: src/utils.js:10 e src/AppManager.js:31-90
Description: Utilização de nomes de variáveis curtos e pouco legíveis no corpo do checkout (`u`, `e`, `p`, `cid`, `cc`). Uso de constantes mágicas como `cc.startsWith("4")`. Variável global `totalRevenue` exposta mas nunca atualizada ou utilizada coerentemente.
Impact: Redução da legibilidade do código-fonte e dificuldades na manutenção por novos desenvolvedores.
Recommendation: Renomear as variáveis para nomes significativos e descritivos (`username`, `email`, `password`, `courseId`, `cardNumber`). Remover variáveis e estados globais redundantes que não são de fato consumidos pela aplicação.

================================
Total: 7 findings
================================
