# Referência: Guidelines de Arquitetura MVC

## Camadas e Responsabilidades

-   **Models (`models/`):**
    -   **Responsabilidade:** Abstrair a camada de dados.
    -   **O que faz:** Define o esquema dos dados, realiza operações de CRUD (Create, Read, Update, Delete) no banco de dados.
    -   **O que NÃO faz:** Não contém lógica de negócio complexa nem lida com requisições HTTP.

-   **Views / Routes (`views/` ou `routes/`):**
    -   **Responsabilidade:** Definir os endpoints da API e lidar com a camada de apresentação (HTTP).
    -   **O que faz:** Mapeia URLs para funções do Controller, recebe requisições e retorna respostas (JSON, HTML, etc.).
    -   **O que NÃO faz:** Não contém lógica de negócio nem acesso direto ao banco de dados. Apenas invoca os Controllers.

-   **Controllers (`controllers/`):**
    -   **Responsabilidade:** Orquestrar o fluxo da aplicação.
    -   **O que faz:** Recebe dados da View/Rota, invoca os Models para buscar ou manipular dados, aplica a lógica de negócio e retorna o resultado para a View/Rota.
    -   **O que NÃO faz:** Não executa queries SQL diretamente (deve usar os Models), não lida diretamente com a formatação da resposta (deve retornar dados para a View).

-   **Composition Root (`app.py` / `server.js`):**
    -   **Responsabilidade:** Ponto de entrada da aplicação.
    -   **O que faz:** Inicializa o framework (Flask, Express), configura middlewares, registra as rotas e inicia o servidor.

-   **Configuração (`config/`):**
    -   **Responsabilidade:** Centralizar as configurações.
    -   **O que faz:** Armazena chaves secretas, URLs de banco de dados, e outras configurações do ambiente. Carregadas a partir de variáveis de ambiente.
