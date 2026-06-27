# AI Process Assessment Agent — Architecture

## Stack

O agente é composto por três camadas:

| Camada | Tecnologia | Responsabilidade |
|---|---|---|
| **Agent** | `.agent.md` (GitHub Copilot) | Orquestra o fluxo conversacional |
| **Skills** | `SKILL.md` por skill | Conhecimento/comportamento para o LLM |
| **MCP Tool** | Python (stdio local) | I/O: salvar o relatório em disco |

> Skills = o modelo executa com base nas instruções.  
> MCP Tool = operação estruturada que o modelo não faz bem sozinho (geração de arquivo com template garantido).

---

## Fluxo de Execução

```
Usuário
  │
  ▼
assessment.agent.md
  │
  ├─ usa skill ──► assessment-question-generation/SKILL.md
  │                (gera perguntas por dimensão + follow-ups)
  │
  ├─ coleta respostas via chat (LLM conduz a entrevista)
  │
  ├─ usa skill ──► assessment-catalog-reader/SKILL.md
  │                (lê tools_catalog.json, faz matching, classifica impacto)
  │
  └─ invoca MCP ──► generate_report tool
                    (recebe dados processados, salva .md em disco)
                          │
                          ▼
                    reports/assessment_{projeto}_{data}.md
```

---

## Componentes

### `assessment.agent.md`

Arquivo principal do agente Copilot. Define:

- **Frontmatter YAML**: nome, descrição, tools MCP que pode invocar
- **Persona**: consultor de adoção de IA em processos de engenharia
- **Fluxo obrigatório**: sempre seguir a sequência — entrevista → análise → relatório
- **Regra de escopo**: foco em processo, nunca em IA na aplicação
- **Regra de output**: sempre salvar o relatório e informar o path ao usuário

```yaml
---
name: "AI Process Assessment Agent"
description: "Conducts a structured assessment to identify AI adoption opportunities in software development and QA processes."
tools:
  - mcp_assessment_agent_generate_report
---
```

---

### `assessment-question-generation/SKILL.md`

Instrui o LLM **como raciocinar para gerar perguntas**, não entrega uma lista fixa.

Conteúdo da skill:
- As 6 dimensões obrigatórias a cobrir
- Critério de pergunta útil: revela se um sub-processo é manual, repetitivo, sujeito a erro humano, ou gera espera/bloqueio
- **Regra de cobertura**: o agente não avança para análise enquanto não tiver sinal sobre cada dimensão
- **Regra de aprofundamento**: se uma resposta indica dor clara, gerar pergunta de follow-up antes de avançar
- **Formato**: uma pergunta por vez, linguagem conversacional, sem jargão de IA

```yaml
---
name: assessment-question-generation
description: 'Guides the agent on how to generate comprehensive questions that uncover all possible AI adoption opportunities in software development and QA processes.'
argument-hint: 'Project context or dimension being explored'
user-invocable: false
---
```

---

### `assessment-catalog-reader/SKILL.md`

Instrui o LLM a ler o catálogo JSON e raciocinar sobre o match entre respostas e oportunidades.

Conteúdo da skill:
- Caminho do catálogo: `./references/tools_catalog.json`
- Estrutura do JSON (campos esperados por entry)
- **Lógica de matching**: um trigger é ativado quando a resposta indica processo manual/dor naquela área
- **Quando `tools[]` está vazio**: usar `create_recommendation` para descrever o tipo de solução e o motivo
- **Priorização**: ordenar por impacto × esforço de adoção

```yaml
---
name: assessment-catalog-reader
description: 'Instructs the agent to read the tools catalog JSON and match collected answers to identified opportunities, recommending available tools or solution types to create.'
argument-hint: 'Collected answers map'
user-invocable: false
---
```

---

### `tools_catalog.json`

Catálogo estático versionado no repositório, dentro do diretório de referências da skill.

**Estrutura de uma entrada:**

```json
{
  "id": "code_review_ai",
  "dimension": "development",
  "trigger_questions_context": ["processo de code review manual", "sem automação de revisão"],
  "title": "Code review assistido por IA",
  "impact": "high",
  "adoption_effort": "low",
  "available_tools": [
    { "name": "GitHub Copilot Code Review", "type": "ide_integration", "url": "https://github.com/features/copilot" },
    { "name": "CodeRabbit", "type": "saas", "url": "https://coderabbit.ai" }
  ],
  "create_recommendation": null
}
```

**Estrutura quando não há ferramenta disponível:**

```json
{
  "id": "knowledge_base_onboarding",
  "dimension": "onboarding",
  "trigger_questions_context": ["base de conhecimento ausente ou desatualizada", "onboarding lento"],
  "title": "Base de conhecimento inteligente para onboarding",
  "impact": "medium",
  "adoption_effort": "medium",
  "available_tools": [],
  "create_recommendation": {
    "type": "RAG",
    "rationale": "Base proprietária + busca semântica sobre documentação interna do time"
  }
}
```

---

### MCP Server — `generate_report` tool

Servidor Python local expondo **uma única tool**. Recebe os dados já processados pelo LLM (via skills) e é responsável apenas por montar o Markdown e salvar em disco.

**Input:**
```json
{
  "project_name": "string",
  "opportunities": [
    {
      "title": "string",
      "dimension": "string",
      "impact": "high | medium | low",
      "adoption_effort": "low | medium | high",
      "available_tools": [...],
      "create_recommendation": null | { "type": "string", "rationale": "string" }
    }
  ],
  "raw_answers_summary": "string"
}
```

**Output:** path do arquivo salvo (`reports/assessment_{project}_{date}.md`)

**Template do relatório gerado:**

```markdown
# AI Assessment Report — {project_name}
**Data:** {date}

## Resumo Executivo
{n} oportunidades identificadas | {n_tools} com ferramenta disponível | {n_create} recomendações de criação

## Oportunidades por Dimensão

### {Dimensão}
#### {Título da Oportunidade}
| Impacto | Esforço de Adoção |
|---------|-----------------|
| Alto    | Baixo           |

**Ferramentas disponíveis:**
- [Nome da ferramenta](url) — tipo

**OU**

**Recomendação de criação:** Tipo RAG  
Motivo: base proprietária + busca semântica sobre documentação interna

---

## Roadmap Sugerido

### Quick Wins (impacto alto + esforço baixo)
### Médio Prazo
### Longo Prazo

## Próximos Passos
```

---

## Registro MCP no `.vscode/mcp.json`

Adicionar ao objeto `servers` existente:

```json
"assessment_agent": {
  "type": "stdio",
  "command": "python",
  "args": ["${workspaceFolder}/mcp_servers/assessment_agent/server.py"]
}
```
