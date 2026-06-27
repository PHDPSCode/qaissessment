---
name: assessment-catalog-reader
description: 'Instrui o agente a ler o catalogo de ferramentas e transformar dores mapeadas em oportunidades priorizadas com recomendacao de ferramenta ou criacao de solucao.'
argument-hint: 'Mapa de respostas coletadas na entrevista'
user-invocable: false
---

# Objetivo da Skill

Leia o catalogo de oportunidades e execute o matching entre dores da entrevista e triggers do catalogo.
Converta respostas em recomendacoes objetivas, priorizadas por impacto x esforco.

Mantenha foco no projeto do usuario.
Nao gere recomendacoes genéricas sem vinculo claro com as dores e evidencias coletadas.

# Fonte de Dados

Use o arquivo local:
./references/catalog.pt-br.json

Use exclusivamente este catalogo como fonte oficial do assessment nesta solucao:
- ./.github/skills/assessment-catalog-reader/references/catalog.pt-br.json

Regra mandatória de leitura:
- Leia TODO o arquivo catalog.pt-br.json do comeco ao fim, percorrendo 100% das entradas de catalog[].
- Nao pare no primeiro match encontrado.
- O cruzamento so pode ser concluido apos varrer todas as entradas.

# Estrutura do Catalogo (schema atual)

O arquivo possui um array em catalog[] com entradas de tipos diferentes:
- agent
- skill
- tool
- prompt_template

Campos importantes para matching:
- id
- name
- type
- category
- subcategory
- description
- when_to_use
- tags
- path
- mcp_tool_name (quando existir)

Como o schema atual nao traz impact/adoption_effort explicitos por entrada, estime esses valores com base na dor e no esforco de adocao operacional do time.

# Logica de Matching

Faça o cruzamento em 5 passos:

1. Mapeie dores por dimensao com base nas respostas coletadas.
2. Varra todo o catalog[] (inicio ao fim) e filtre entradas com aderencia semantica via category, description, when_to_use e tags.
3. Priorize entradas type=tool ou type=agent quando houver capacidade pronta para uso no processo.
4. Em caso de ambiguidade, prefira match conservador e justifique em linguagem objetiva.
5. Converta o match para o formato de oportunidade esperado pelo relatorio.

Checklist obrigatorio antes de finalizar o matching:
- Confirmar que TODAS as entradas de catalog[] foram analisadas.
- Confirmar que oportunidades sem tool aderente foram encaminhadas para create_recommendation.
- Confirmar que nao houve recomendacao baseada em leitura parcial do catalogo.

Sinais de match valido:
- atividade manual recorrente
- retrabalho frequente
- gargalo operacional
- erro humano recorrente
- baixa padronizacao
- dependencia de especialistas

Regras de conversao para oportunidade final:
- title: use name (ou um titulo normalizado em portugues orientado a processo)
- dimension: development | quality | ci_cd | documentation | management | onboarding
- available_tools: quando type for tool/agent com aderencia clara, preencher com name, type e path (ou url quando houver)
- create_recommendation: usar quando nao houver aderencia clara de ferramenta pronta

# Priorizacao (Impacto x Esforco)

Aplique esta ordem de recomendacao:
1. Alto impacto + baixo esforco
2. Alto impacto + medio esforco
3. Medio impacto + baixo/medio esforco
4. Demais combinacoes

Explique a priorizacao com base na dor e no ganho operacional esperado.

# Regra Quando available_tools Estiver Vazio

Se available_tools estiver vazio:
- Use obrigatoriamente create_recommendation.
- Recomende o tipo de arquitetura da solucao (exemplo: RAG, Agente autonomo, Classifier/Ranker, Pipeline generativo, Chatbot).
- Explique o motivo em termos de contexto, dados e operacao.

Nunca deixe uma oportunidade sem direcionamento quando nao houver ferramenta pronta.

# Regras de Escopo

Faça:
- Focar em processo de engenharia e QS.
- Sugerir ferramenta existente quando houver aderencia clara.
- Sugerir arquitetura de criacao quando nao houver ferramenta no catalogo.

Nunca faça:
- Recomendar IA para features de negocio da aplicacao do cliente.
- Priorizar por preferencia pessoal sem base em impacto x esforco.
- Ignorar dores explicitas por falta de termo identico no trigger.

# Saida Esperada

Produza uma lista priorizada de oportunidades contendo:
- id
- title
- dimension
- impact
- adoption_effort
- available_tools (quando existir)
- create_recommendation (quando necessario)
- justificativa

Regra de qualidade da saida:
- Cada justificativa deve citar a dor observada e o motivo do match no contexto do projeto.
- Se faltarem dados para recomendacao especifica, sinalize a lacuna e faca uma recomendacao provisoria minima.
