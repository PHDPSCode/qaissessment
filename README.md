# AI Process Assessment Agent

Projeto de portfólio focado em avaliação de processos de engenharia de software e qualidade (QS), com apoio de IA.

A solução conduz uma entrevista estruturada, identifica dores operacionais, cruza oportunidades com um catálogo de ferramentas e gera relatórios executivos em Markdown (completo e resumido).

## Objetivo

Ajudar times de engenharia e QA a responderem:

- Onde há trabalho manual e repetitivo
- Onde existe gargalo de qualidade, documentação e onboarding
- Quais oportunidades de IA têm melhor relação impacto x esforço
- O que pode ser resolvido com ferramentas já existentes e o que precisa ser criado

## O que este repositório demonstra

- Design de agente para fluxo consultivo orientado a processo
- Uso de skills para raciocínio guiado e cobertura por dimensão
- Uso de MCP Server local para geração de artefato final confiável
- Geração de relatórios acionáveis para tomada de decisão

## Arquitetura da solução

A arquitetura está organizada em 3 camadas:

- Agent (GitHub Copilot): orquestra entrevista, análise e decisão
- Skills: orientam o modelo para perguntar, analisar e priorizar
- MCP Server (Python): recebe os dados estruturados e gera os relatórios

Fluxo resumido:

1. O agente conduz a entrevista por dimensões do processo
2. As respostas são mapeadas para oportunidades
3. O catálogo é consultado para encontrar ferramentas aderentes
4. O MCP gera 2 relatórios em Markdown na pasta reports

## Dimensões avaliadas

- Desenvolvimento
- Qualidade
- CI/CD
- Documentação
- Gestão
- Onboarding

## Estrutura do repositório

- .github/skills: instruções de raciocínio do agente e catálogo
- mcp_servers/assessment_agent: servidor MCP e geração dos relatórios
- docs: visão de arquitetura, overview e plano de implementação
- reports: saídas geradas durante as execuções

## Tecnologias

- Python 3.11+
- MCP Python SDK (pacote mcp)
- GitHub Copilot com agente customizado
- Markdown para documentação e entrega dos relatórios

## Como executar localmente

Pré-requisitos:

- Python 3.11 ou superior
- VS Code com GitHub Copilot

Passos:

1. Criar e ativar ambiente virtual

   Windows PowerShell:
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Instalar dependências

   pip install -r mcp_servers/assessment_agent/requirements.txt

3. Subir o servidor MCP local

   python mcp_servers/assessment_agent/server.py

4. Configurar o servidor no VS Code

   Em .vscode/mcp.json, registrar o servidor apontando para mcp_servers/assessment_agent/server.py.

## Saídas geradas

O servidor gera dois arquivos por execução na pasta reports:

- relatorio_assessment_nome_projeto_data.md
- relatorio_assessment_nome_projeto_resumido_data.md

Conteúdo típico:

- Resumo executivo do projeto
- Dores principais identificadas
- Oportunidades priorizadas
- Sugestões com ferramentas existentes
- Recomendações de criação de novas soluções
- Próximos passos para piloto e rollout

## Diferenciais do projeto

- Foco em processo (não em features isoladas)
- Priorização prática para adoção de IA
- Entrega final estruturada para liderança técnica
- Base pronta para evoluir para produto interno de assessment

## Roadmap sugerido

- Melhorar normalização de texto e acentuação dos relatórios
- Adicionar testes automatizados para o gerador de relatórios
- Evoluir catálogo com versionamento por domínio
- Incluir score quantitativo de maturidade por dimensão
- Publicar exemplo de execução end-to-end com dados fictícios

## Autor

Projeto criado para portfólio técnico em IA aplicada a Engenharia de Software e Qualidade.
