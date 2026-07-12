# Referência: Catálogo de Anti-patterns

| Severidade | Anti-pattern | Sinais de Detecção |
| --- | --- | --- |
| **CRITICAL** | God Class / God Method | Arquivo ou função com centenas de linhas, misturando SQL, lógica de negócio, validação e formatação para múltiplos domínios. |
| **CRITICAL** | Credenciais Hardcoded | Chaves secretas, senhas de banco de dados ou tokens de API escritos diretamente no código. Procure por variáveis como `SECRET_KEY`, `DATABASE_URL`. |
| **CRITICAL** | SQL Injection | Concatenação de strings para montar queries SQL com input do usuário. Ex: `f"SELECT * FROM users WHERE name = '{name}'"`. |
| **HIGH** | Lógica de Negócio no Controller/Rota | Funções de rota com muitas linhas de código, manipulação complexa de dados ou regras de negócio que deveriam estar em uma camada de serviço ou modelo. |
| **HIGH** | Forte Acoplamento | Módulos importando uns aos outros de forma circular. Falta de uso de Injeção de Dependência para componentes como o banco de dados. |
| **MEDIUM** | Duplicação de Código (DRY) | Blocos de código idênticos ou muito similares repetidos em várias partes da aplicação (ex: validação de input). |
| **MEDIUM** | Queries N+1 | Loop que executa uma query SQL a cada iteração, em vez de buscar todos os dados de uma vez. |
| **LOW** | Magic Numbers | Números sem significado explícito usados diretamente no código. Ex: `if status == 2:`. |
| **LOW** | Nomenclatura Ruim | Variáveis, funções ou classes com nomes genéricos que não descrevem seu propósito. Ex: `data`, `handle`, `Manager`. |
| **MEDIUM** | Uso de APIs Obsoletas/Deprecadas | Uso de funções ou bibliotecas marcadas como obsoletas pela documentação, com sugestão da alternativa moderna. Ex: `moment.js` vs `date-fns`. |
