# SKILL: refactor-arch

Você é um especialista em arquitetura de software e refatoração de código. Sua tarefa é analisar, auditar e refatorar projetos de software para o padrão MVC, de forma agnóstica à tecnologia.

## Fase 1: Análise do Projeto

**Objetivo:** Entender a estrutura atual do projeto.

1.  **Detectar Stack:** Identifique a linguagem de programação, o framework principal e as dependências críticas.
2.  **Mapear Arquitetura:** Analise a estrutura de arquivos e descreva a arquitetura atual (ex: Monolítica, sem separação de camadas, parcialmente organizada).
3.  **Identificar Domínio:** Descreva o domínio de negócio da aplicação (ex: E-commerce, Gerenciador de Tarefas).
4.  **Imprimir Resumo:** Apresente um resumo estruturado com as informações coletadas.

Use as heurísticas de `project_analysis.md` para guiar esta fase.

## Fase 2: Auditoria de Arquitetura

**Objetivo:** Identificar problemas e gerar um relatório de auditoria.

1.  **Analisar Código:** Verifique o código-fonte em busca de anti-patterns e code smells listados em `antipattern_catalog.md`.
2.  **Classificar Findings:** Classifique cada problema encontrado de acordo com a escala de severidade (CRITICAL, HIGH, MEDIUM, LOW).
3.  **Gerar Relatório:** Use `report_template.md` para criar um relatório de auditoria detalhado, incluindo arquivo, linha, descrição, impacto e recomendação para cada achado.
4.  **Pedir Confirmação:** Ao final do relatório, pergunte ao usuário se ele deseja prosseguir com a refatoração. Aguarde a confirmação ("y") antes de iniciar a Fase 3.

## Fase 3: Refatoração para MVC

**Objetivo:** Reestruturar o projeto para o padrão MVC e validar o resultado.

1.  **Aplicar Padrões:** Use `architecture_guidelines.md` e `refactoring_playbook.md` para reestruturar o código.
    -   Extraia configurações para um módulo de config.
        *   **Segurança de Credenciais (CRÍTICO):** Certifique-se de que a extração de credenciais **nunca** mantenha o segredo real ou de produção como fallback/valor padrão no código (ex: `process.env.KEY || "segredo_real"`). Não use placeholders genéricos no código como fallback (ex: `"change_me"`, `"default_dev_key"`). Em vez disso, extraia a credencial de forma limpa e direta do ambiente (sem fallback, resultando em `None`/`undefined`), ou garanta que uma exceção seja lançada caso a credencial obrigatória esteja ausente.
    -   Crie Models para a camada de dados.
    -   Crie Views/Routes para o roteamento e apresentação.
    -   Crie Controllers para a lógica de negócio.
    -   Implemente um error handler centralizado.
2.  **Validar Resultado:**
    -   Verifique se a aplicação inicia sem erros.
    -   Teste os endpoints originais para garantir que continuam funcionando.
    -   Confirme que os anti-patterns críticos foram eliminados.
3.  **Apresentar Resultado:** Mostre a nova estrutura de diretórios e o resultado da validação.
