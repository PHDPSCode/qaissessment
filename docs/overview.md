# AI Process Assessment Agent — Overview

## Objetivo

Agente conversacional que conduz uma entrevista estruturada com o usuário sobre seu projeto de software, com o objetivo de identificar **oportunidades de aplicação de IA no processo** (não na aplicação em si).

O escopo é exclusivamente o processo de engenharia e qualidade:
- Como o time desenvolve, revisa e entrega código
- Como testes são escritos e executados
- Como CI/CD é configurado e mantido
- Como documentação é produzida
- Como o backlog é gerenciado e estimado
- Como o onboarding de novos membros funciona

Ao final da entrevista, o agente:
1. Cruza as respostas com um catálogo de ferramentas disponíveis
2. Para oportunidades sem ferramenta pronta, recomenda o tipo de solução a criar
3. Gera um relatório em Markdown com diagnóstico, recomendações priorizadas e roadmap sugerido

---

## Escopo do MVP

- Agente GitHub Copilot (`.agent.md`) rodando no VS Code
- Skills como base de conhecimento para o LLM (sem lógica de código)
- MCP Server local com uma tool de geração de relatório
- Catálogo de ferramentas em JSON estático versionado no repositório

---

## Dimensões de Avaliação

O agente cobre 6 dimensões do processo:

| Dimensão | O que avalia |
|---|---|
| **Desenvolvimento** | Code review, geração de código, detecção de bugs, pair programming |
| **Qualidade** | Escrita de testes, análise de falhas, cobertura, relatórios de bugs |
| **CI/CD** | Configuração de pipelines, análise de falhas de build, deploy |
| **Documentação** | Escrita de docs, changelogs, comentários de código, ADRs |
| **Gestão** | Estimativas, organização de backlog, priorização, reports |
| **Onboarding** | Base de conhecimento, padronização, aceleração de novos membros |

---

## Tipos de Recomendação

Quando uma oportunidade não tem ferramenta disponível no catálogo, o agente recomenda o tipo de solução a criar:

| Tipo | Quando aplicar |
|---|---|
| **Chatbot conversacional** | Consulta de base de conhecimento, suporte a dúvidas, onboarding |
| **Agente autônomo** | Tarefas com múltiplos passos, análise + ação (ex: triagem de bugs) |
| **Pipeline generativo** | Geração em batch — docs, changelogs, summaries, release notes |
| **Classifier / Ranker** | Priorização de backlog, classificação de defeitos, triagem |
| **RAG** | Base de conhecimento proprietária, busca semântica sobre docs internas |