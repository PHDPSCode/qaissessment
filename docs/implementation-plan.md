# AI Process Assessment Agent — Implementation Plan

## Estrutura de Arquivos a Criar

```
c:\git\capacitacao\
│
├── .github/
│   ├── agents/
│   │   └── assessment.agent.md                        ← Copilot Agent definition
│   │
│   └── skills/
│       ├── assessment-question-generation/
│       │   └── SKILL.md                               ← Skill de geração de perguntas
│       │
│       └── assessment-catalog-reader/
│           ├── SKILL.md                               ← Skill de leitura do catálogo
│           └── references/
│               └── tools_catalog.json                 ← Catálogo de ferramentas (dados)
│
├── mcp_servers/
│   └── assessment_agent/
│       ├── server.py                                  ← Entry point MCP (stdio)
│       └── report_generator.py                        ← Lógica de geração do Markdown
│
└── reports/                                           ← Relatórios gerados (output)
    └── assessment_{projeto}_{data}.md
```

---

## Sequência de Implementação

### Fase 1 — Dados Base

**1. `tools_catalog.json`**
- Modelar as primeiras oportunidades cobrindo os agentes ja desenvolvidos
- Validar estrutura: cada entrada tem `id`, `dimension`, `trigger_questions_context`, `title`, `impact`, `adoption_effort`
- Preencher com ferramentas do ecossistema GitHub/Microsoft + agentes ja desenvolvidos internamente
- o catálogo é incremental

---

### Fase 2 — Skills

**2. `assessment-question-generation/SKILL.md`**
- Definir as 6 dimensões com descrição do que cada uma cobre
- Escrever os critérios de uma pergunta útil (manual, repetitivo, sujeito a erro, gera espera)
- Definir regra de cobertura obrigatória por dimensão
- Definir regra de follow-up quando resposta indica dor clara
- Definir formato conversacional

**3. `assessment-catalog-reader/SKILL.md`**
- Indicar o path do catálogo (`./references/tools_catalog.json`)
- Descrever a estrutura de campos do JSON
- Escrever a lógica de matching baseada no contexto das respostas
- Definir priorização por impacto × esforço
- Definir o comportamento quando `available_tools[]` está vazio

---

### Fase 3 — MCP Server

**4. `mcp_servers/assessment_agent/report_generator.py`**
- Recebe `project_name`, `opportunities[]`, `raw_answers_summary`
- Monta o Markdown seguindo o template definido
- Salva em `reports/assessment_{project}_{date}.md`
- Retorna o path do arquivo

**5. `mcp_servers/assessment_agent/server.py`**
- Servidor MCP stdio usando `mcp` SDK Python
- Expõe a tool `generate_report` delegando para `report_generator.py`
- Sem lógica de análise — apenas I/O

---

### Fase 4 — Agente

**6. `.github/agents/assessment.agent.md`**
- Frontmatter com `name`, `description`, tools MCP
- Persona: consultor de adoção de IA em processos de engenharia
- Fluxo obrigatório documentado no corpo do arquivo
- Referências às skills nos momentos certos do fluxo
- Regras de escopo e output

---

### Fase 5 — Validação

**7. Teste end-to-end**
- Ativar o agente no VS Code com um projeto real ou fictício
- Verificar se as perguntas cobrem todas as 6 dimensões
- Verificar se o matching com o catálogo está correto
- Verificar se o relatório gerado está completo e no formato esperado

---