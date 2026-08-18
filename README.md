# Skill de Refatoração MVC com IA

Este repositório contém a skill `/refactor-arch`, um agente de IA que audita e refatora projetos legados para a arquitetura MVC, corrigindo falhas de segurança, performance e qualidade de código.

---

## Anti-Padrões Identificados

A análise manual dos projetos-alvo revelou vulnerabilidades e "code smells" críticos, que se tornaram o foco da skill:

-   **Críticos:** SQL Injection, credenciais hardcoded, criptografia fraca e exposição de dados sensíveis.
-   **Altos:** "God Classes" e lógica de negócio misturada às rotas.
-   **Médios/Baixos:** Queries N+1, duplicação de código, "magic numbers"

---

## Design da Skill `refactor-arch`

A skill opera em três fases para garantir um processo estruturado e seguro:

1.  **Análise:** Detecta a stack tecnológica (Python/Flask, Node/Express) e a arquitetura atual.
2.  **Auditoria:** Gera um relatório detalhado dos problemas encontrados, baseado em um catálogo de anti-padrões, e **pausa para confirmação do usuário**.
3.  **Refatoração:** Aplica as correções, reestruturando o código para o padrão MVC, movendo segredos para arquivos `.env` e otimizando queries.

A abordagem agnóstica é garantida por heurísticas que adaptam a refatoração à tecnologia detectada em tempo de execução.

---

## Resultados da Refatoração

A skill foi executada com sucesso nos três projetos, convertendo código monolítico em aplicações MVC mais seguras e organizadas.

-   **Projeto 1 (Loja Virtual API / `code-smells-project`):** 8 achados (3 Críticos, 2 Altos, 2 Médios, 1 Baixo). Foco em resolver Injeção de SQL generalizada, vazamento de credenciais (extraídas do ambiente de forma estrita, sem fallbacks/placeholders) e acoplamento de notificações no controller.
-   **Projeto 2 (Frankenstein LMS API / `ecommerce-api-legacy`):** 7 achados (2 Críticos, 2 Altos, 2 Médios, 1 Baixo). Foco em resolver "God Class", credenciais hardcoded (extraídas do ambiente de forma estrita, sem fallbacks/placeholders) e otimizar queries N+1.
-   **Projeto 3 (Task Manager API / `task-manager-api`):** 7 achados (3 Críticos, 1 Alto, 3 Médios, 0 Baixos). Foco em resolver lógica de negócio nas rotas, credenciais hardcoded (extraídas do ambiente de forma estrita, sem fallbacks/placeholders) e melhorar a abstração dos models.

#### Checklist de Validação
- [x] Stack tecnológica identificada corretamente nos 3 projetos.
- [x] Relatório de auditoria gerado com mais de 5 findings para cada projeto.
- [x] Skill aguardou confirmação do usuário antes de modificar os arquivos.
- [x] Todas as aplicações iniciaram e responderam corretamente aos endpoints após a refatoração.

---

## Como Executar

#### 1. Pré-requisitos
-   Node.js 18+ e Python 3.10+
-   Gemini CLI: `npm install -g @google/gemini-cli`
-   Chave de API: `export GEMINI_API_KEY="SUA_CHAVE_AQUI"`

#### 2. Execução
Navegue até a pasta de um dos projetos (`code-smells-project`, `ecommerce-api-legacy`, `task-manager-api`) e execute:
```bash
gemini "/refactor-arch"
```
A skill irá gerar o relatório na tela. **Salve essa saída** no arquivo `reports/audit-project-X.md` correspondente. Depois, confirme a refatoração digitando `y`.

---

## Como Validar (Testes Manuais)
Após a execução da skill, use os comandos abaixo para garantir que as APIs continuam funcionando.

#### ── Projeto 1 (E-commerce / `code-smells-project`) ──────────────────────────────────
```bash
# Servidor
python3 src/app.py
# Teste (em outro terminal)
curl -s http://localhost:5000/produtos
```

#### ── Projeto 2 (LMS / `ecommerce-api-legacy`) ──────────────────────────────────────────
```bash
# Servidor
node src/app.js
# Teste (em outro terminal)
curl -s http://localhost:3000/api/courses
```

#### ── Projeto 3 (Task Manager / `task-manager-api`) ─────────────────────────────────
```bash
# Setup (apenas na primeira vez)
python3 seed.py
# Servidor
python3 src/app.py
# Teste (em outro terminal)
curl -s http://localhost:5001/reports/summary
```


## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```# mba-ia-refactor-projects-skill
