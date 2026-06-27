from __future__ import annotations

import json
from datetime import datetime
from getpass import getuser
from pathlib import Path
from typing import Any


def _sanitize_project_name(project_name: str) -> str:
    sanitized = "".join(ch if ch.isalnum() else "_" for ch in project_name.strip().lower())
    sanitized = "_".join(part for part in sanitized.split("_") if part)
    return sanitized or "project"


def _normalize_level(value: str, default: str) -> str:
    value_l = value.strip().lower()
    if value_l in {"low", "medium", "high"}:
        return value_l
    return default


def _label_complexity(value: str) -> str:
    mapping = {"low": "Baixa Complexidade", "medium": "Média Complexidade", "high": "Alta Complexidade"}
    return mapping.get(value, "Alta Complexidade")


def _label_dimension(value: str) -> str:
    mapping = {
        "development": "Desenvolvimento",
        "quality": "Qualidade",
        "cicd": "CI/CD",
        "ci_cd": "CI/CD",
        "documentation": "Documentação",
        "management": "Gestão",
        "onboarding": "Onboarding",
    }
    return mapping.get(value.lower(), value.replace("_", " ").title())


def _complexity_rank(adoption_effort: str) -> int:
    ranking = {"low": 1, "medium": 2, "high": 3}
    return ranking.get(adoption_effort, 4)


def _impact_rank(impact: str) -> int:
    ranking = {"high": 1, "medium": 2, "low": 3}
    return ranking.get(impact, 4)


def _estimate_roi(impact: str, adoption_effort: str) -> str:
    if impact == "high" and adoption_effort == "low":
        return "Muito alto, com retorno rapido e baixa friccao de adocao."
    if impact == "high" and adoption_effort == "medium":
        return "Alto, com ganho relevante apos estruturacao inicial."
    if impact == "medium" and adoption_effort == "low":
        return "Bom, com melhoria operacional visivel em curto prazo."
    if impact == "medium" and adoption_effort == "medium":
        return "Moderado, dependente de disciplina de execucao e governanca."
    if impact == "high" and adoption_effort == "high":
        return "Alto no longo prazo, exigindo investimento inicial relevante."
    return "Moderado a baixo, recomendado validar por piloto controlado."


def _suggestion_name(opportunity: dict[str, Any]) -> str:
    title = str(opportunity.get("title", "")).strip()
    if title:
        return title

    dimension = _label_dimension(str(opportunity.get("dimension", "processo")))
    return f"Assistente de IA para {dimension}"


def _tool_suggestions(opportunity: dict[str, Any]) -> list[str]:
    available_tools = opportunity.get("available_tools", []) or []
    if available_tools:
        suggestions: list[str] = []
        for tool in available_tools:
            tool_name = str(tool.get("name", "Ferramenta sem nome")).strip()
            tool_type = str(tool.get("type", "desconhecido")).strip()
            tool_url = str(tool.get("url", "")).strip()
            if tool_url:
                suggestions.append(
                    f"Ferramenta existente no catálogo: [{tool_name}]({tool_url}) ({tool_type})"
                )
            else:
                suggestions.append(f"Ferramenta existente no catálogo: {tool_name} ({tool_type})")
        return suggestions

    create_rec = opportunity.get("create_recommendation")
    rec_type = "solucao customizada"
    rec_reason = "Aderente ao contexto mapeado na entrevista."
    if isinstance(create_rec, dict):
        rec_type = str(create_rec.get("type", rec_type)).strip() or rec_type
        rec_reason = str(create_rec.get("rationale", rec_reason)).strip() or rec_reason

    base_suggestions = {
        "rag": [
            "Azure AI Search + embeddings para indexacao semantica",
            "LangChain ou LlamaIndex para pipeline de recuperacao",
            "Banco vetorial (exemplo: PostgreSQL com pgvector)",
        ],
        "agente autonomo": [
            "MCP com Python para orquestracao de ferramentas",
            "Fila de tarefas (exemplo: Celery ou Azure Queue)",
            "Observabilidade com logs estruturados e trilha de auditoria",
        ],
        "classifier/ranker": [
            "Modelos de classificacao supervisionada",
            "Features de priorizacao com historico de backlog",
            "Pipeline de avaliacao com metricas de precisao",
        ],
        "pipeline generativo": [
            "Templates versionados de geracao",
            "Execucao batch em CI/CD",
            "Revisao humana assistida antes de publicar",
        ],
        "chatbot": [
            "Canal corporativo (Teams/Slack) integrado a base interna",
            "RAG para respostas contextualizadas",
            "Guardrails de conteudo e autorizacao por perfil",
        ],
    }

    rec_key = rec_type.strip().lower()
    mapped = base_suggestions.get(rec_key, ["Stack Python + MCP para implementar a solucao de forma incremental"])
    return [f"Criar {rec_type}: {rec_reason}"] + mapped


def _dimension_default_pain(dimension: str) -> str:
    mapping = {
        "development": "alto esforco manual e retrabalho no fluxo de desenvolvimento",
        "quality": "defeitos recorrentes e baixa previsibilidade na validacao",
        "cicd": "gargalos e falhas operacionais no pipeline de entrega",
        "ci_cd": "gargalos e falhas operacionais no pipeline de entrega",
        "documentation": "falta de contexto acessivel e conhecimento disperso",
        "management": "priorizacao e planejamento com baixa qualidade de entrada",
        "onboarding": "ramp-up lento por dependencia de conhecimento tacito",
    }
    return mapping.get(dimension.lower(), "gargalos operacionais recorrentes no processo")


def _dimension_example(dimension: str) -> str:
    mapping = {
        "development": "em um PR com alta complexidade, a ferramenta sinaliza riscos e checklist tecnico antes do merge",
        "quality": "ao receber uma historia, a ferramenta sugere cenarios de teste criticos e cobertura minima",
        "cicd": "quando um build falha, a ferramenta resume causa provavel e recomenda correcao priorizada",
        "ci_cd": "quando um build falha, a ferramenta resume causa provavel e recomenda correcao priorizada",
        "documentation": "apos um refinamento, a ferramenta gera e atualiza automaticamente o resumo tecnico e decisoes",
        "management": "durante o refinamento, a ferramenta destaca lacunas de requisito e risco de retrabalho",
        "onboarding": "um novo membro consulta a base e recebe orientacao contextual de processo e regras do time",
    }
    return mapping.get(dimension.lower(), "a ferramenta reduz etapas manuais e melhora a consistencia operacional")


def _trim_terminal_punctuation(text: str) -> str:
    return text.strip().rstrip(".;:!?")


def _build_opportunity_summary(opportunity: dict[str, Any], process: str) -> str:
    dimension = str(opportunity.get("dimension", "")).strip()
    justification = str(opportunity.get("justificativa", "")).strip()
    explicit_pain = str(opportunity.get("pain", "")).strip()

    pain = _trim_terminal_punctuation(explicit_pain or justification or _dimension_default_pain(dimension))

    available_tools = opportunity.get("available_tools", []) or []
    if available_tools:
        primary_tool = str(available_tools[0].get("name", "ferramenta existente do catalogo")).strip()
        how = (
            f"A ferramenta existente no catalogo ({primary_tool}) ajuda no processo de {process} "
            "ao automatizar etapas manuais, padronizar decisoes e reduzir retrabalho."
        )
    else:
        create_rec = opportunity.get("create_recommendation")
        rec_type = "solucao customizada"
        if isinstance(create_rec, dict):
            rec_type = str(create_rec.get("type", rec_type)).strip() or rec_type
        how = (
            f"A criacao de uma solucao do tipo {rec_type} ajuda no processo de {process} "
            "ao centralizar contexto, orientar execucao e reduzir dependencia de conhecimento disperso."
        )

    example = _dimension_example(dimension)
    return f"Dor tratada: {pain}. Como a ferramenta ajuda: {how} Exemplo: {example}."


def _default_user_name() -> str:
    try:
        user = getuser().strip()
        return user or "usuario_desconhecido"
    except Exception:
        return "usuario_desconhecido"


def _format_raw_answers_summary(raw_answers_summary: Any) -> list[str]:
    if isinstance(raw_answers_summary, str):
        summary_text = raw_answers_summary.strip()
        if not summary_text:
            return ["Resumo nao informado pelo usuario."]

        # Se vier string JSON, tenta converter para formato legível.
        try:
            parsed = json.loads(summary_text)
            raw_answers_summary = parsed
        except Exception:
            return [summary_text]

    if isinstance(raw_answers_summary, dict):
        lines: list[str] = []
        for dimension_key, payload in raw_answers_summary.items():
            dimension_label = _label_dimension(str(dimension_key).replace("-", "_"))

            if isinstance(payload, dict):
                status = str(payload.get("status", "nao informado")).strip()
                evidence = str(payload.get("evidence", "nao informada")).strip()
                lines.append(f"- {dimension_label}: status {status}. Evidencia: {evidence}")
            else:
                lines.append(f"- {dimension_label}: {str(payload).strip()}")

        return lines or ["Resumo nao informado pelo usuario."]

    if isinstance(raw_answers_summary, list):
        lines = [f"- {str(item).strip()}" for item in raw_answers_summary if str(item).strip()]
        return lines or ["Resumo nao informado pelo usuario."]

    if raw_answers_summary is None:
        return ["Resumo nao informado pelo usuario."]

    return [str(raw_answers_summary).strip() or "Resumo nao informado pelo usuario."]


def _extract_pain_points(raw_answers_summary: Any, opportunities: list[dict[str, Any]]) -> list[str]:
    pain_keywords = [
        "manual",
        "retrabalho",
        "gargalo",
        "lento",
        "atras",
        "erro",
        "falha",
        "ausente",
        "desatualizada",
        "dependencia",
    ]

    pains: list[str] = []

    if isinstance(raw_answers_summary, str):
        try:
            parsed = json.loads(raw_answers_summary)
            raw_answers_summary = parsed
        except Exception:
            text = raw_answers_summary.strip()
            if text:
                lowered = text.lower()
                if any(keyword in lowered for keyword in pain_keywords):
                    pains.append(text)

    if isinstance(raw_answers_summary, dict):
        for key, payload in raw_answers_summary.items():
            dimension_label = _label_dimension(str(key).replace("-", "_"))
            if isinstance(payload, dict):
                status = str(payload.get("status", "")).strip().lower()
                evidence = str(payload.get("evidence", "")).strip()
                evidence_l = evidence.lower()
                if status in {"oportunidade", "critico", "crítico", "gap"} or any(
                    keyword in evidence_l for keyword in pain_keywords
                ):
                    if evidence:
                        pains.append(f"{dimension_label}: {evidence}")
            else:
                text = str(payload).strip()
                if text and any(keyword in text.lower() for keyword in pain_keywords):
                    pains.append(f"{dimension_label}: {text}")

    if not pains:
        for opp in opportunities:
            justification = str(opp.get("justificativa", "")).strip()
            summary = str(opp.get("summary", "")).strip()
            source = justification or summary
            if source:
                pains.append(source)

    # Remove duplicados preservando ordem e limita a lista para objetividade.
    deduped: list[str] = []
    seen: set[str] = set()
    for item in pains:
        normalized = item.strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            deduped.append(normalized)

    return deduped[:5]


def _build_pain_paragraph(pain_points: list[str]) -> str:
    if not pain_points:
        return "Nao foram reportadas dores operacionais criticas no contexto atual do projeto."

    top = [_to_natural_pain_phrase(point) for point in pain_points[:3]]
    return "; ".join(top) + "."


def _to_natural_pain_phrase(pain_text: str) -> str:
    text = pain_text.strip().rstrip(".;")
    if ":" not in text:
        return text

    dimension, detail = text.split(":", 1)
    dim = dimension.strip().lower()
    detail_text = detail.strip()

    if not detail_text:
        return text

    mapping = {
        "desenvolvimento": "na etapa de desenvolvimento",
        "qualidade": "na etapa de qualidade",
        "ci/cd": "na etapa de CI/CD",
        "documentação": "na etapa de documentacao",
        "documentacao": "na etapa de documentacao",
        "gestão": "na etapa de gestao",
        "gestao": "na etapa de gestao",
        "onboarding": "no onboarding",
    }

    prefix = mapping.get(dim)
    if prefix:
        return f"{prefix}, {detail_text}"

    return text


def _build_project_summary_text(
    project_name: str,
    raw_answers_summary: Any,
    pain_points: list[str],
) -> str:
    def _strip_pain_clause(text: str) -> str:
        marker = " Como principais dores, destacam-se:"
        if marker in text:
            return text.split(marker, 1)[0].rstrip() + "."
        return text

    summary_name = project_name
    objective = ""
    technologies_text = ""

    if isinstance(raw_answers_summary, str):
        try:
            parsed = json.loads(raw_answers_summary)
            raw_answers_summary = parsed
        except Exception:
            plain_text = raw_answers_summary.strip()
            if plain_text:
                return _strip_pain_clause(plain_text)

    if isinstance(raw_answers_summary, dict):
        summary_name = str(raw_answers_summary.get("project_name", project_name)).strip() or project_name
        objective = str(
            raw_answers_summary.get("objective", raw_answers_summary.get("objetivo", ""))
        ).strip()

        technologies = raw_answers_summary.get("technologies", raw_answers_summary.get("tecnologias", []))
        if isinstance(technologies, list):
            cleaned = [str(item).strip() for item in technologies if str(item).strip()]
            if cleaned:
                technologies_text = ", ".join(cleaned)
        elif isinstance(technologies, str) and technologies.strip():
            technologies_text = technologies.strip()

    base_sentence = f"O projeto '{summary_name}'"
    if objective:
        base_sentence += f" tem como objetivo {objective}."
    else:
        base_sentence += " foi analisado para identificar oportunidades de IA no processo de engenharia e QS."

    if technologies_text:
        base_sentence += f" Foram identificadas tecnologias como {technologies_text}."

    # O resumo do projeto deve trazer contexto e objetivo, sem listar dores.

    return _strip_pain_clause(base_sentence)


def _first_sentence(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        return ""

    for sep in [". ", "! ", "? "]:
        if sep in cleaned:
            return cleaned.split(sep, 1)[0].strip().rstrip(".!?") + "."

    return cleaned.rstrip(".!?") + "."


def _clean_tool_name_for_compact_list(suggestion: str) -> str:
    clean = suggestion.replace("Ferramenta existente no catálogo: ", "")
    clean = clean.replace("Ferramenta existente no catalogo: ", "")
    clean = clean.replace("[", "").replace("]", "")
    clean = clean.split("(")[0].strip()
    return clean


def _build_resumido_opportunity_summary(opportunity: dict[str, Any], process: str) -> str:
    summary = str(opportunity.get("summary", "")).strip()
    if summary:
        return _first_sentence(summary)

    pain = _trim_terminal_punctuation(
        str(opportunity.get("pain", "")).strip() or str(opportunity.get("justificativa", "")).strip()
    )
    if pain:
        return f"{pain}."

    return (
        f"Melhoria no processo de {process} com reducao de retrabalho, ganho de previsibilidade "
        "e aceleracao do ciclo operacional."
    )


def _build_resumido_next_steps_paragraph() -> str:
    return (
        "O plano de ação envolve validar as oportunidades com as lideranças, definir KPIs de sucesso e "
        "executar um piloto rápido de 2 a 4 semanas. Em seguida, deve-se planejar um rollout progressivo, "
        "garantindo a governança de dados, segurança e as responsabilidades operacionais."
    )


def generate_assessment_report(
    project_name: str,
    opportunities: list[dict[str, Any]],
    raw_answers_summary: Any,
    user_name: str | None = None,
) -> str:
    try:
        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_datetime = now.strftime("%Y-%m-%d %H:%M:%S")
        resolved_user_name = (user_name or "").strip() or _default_user_name()
        safe_project_name = _sanitize_project_name(project_name)

        workspace_root = Path(__file__).resolve().parents[2]
        reports_dir = workspace_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)

        report_path_complete = reports_dir / f"relatorio_assessment_{safe_project_name}_{current_date}.md"
        report_path_resumido = reports_dir / f"relatorio_assessment_{safe_project_name}_resumido_{current_date}.md"

        total_opportunities = len(opportunities)
        opportunities_with_tools = sum(1 for opp in opportunities if opp.get("available_tools"))
        opportunities_to_create = sum(1 for opp in opportunities if opp.get("create_recommendation"))

        normalized_opportunities: list[dict[str, Any]] = []
        for opp in opportunities:
            normalized_impact = _normalize_level(str(opp.get("impact", "medium")), default="medium")
            normalized_effort = _normalize_level(str(opp.get("adoption_effort", "medium")), default="medium")
            normalized_opp = dict(opp)
            normalized_opp["impact"] = normalized_impact
            normalized_opp["adoption_effort"] = normalized_effort
            normalized_opportunities.append(normalized_opp)

        sorted_opportunities = sorted(
            normalized_opportunities,
            key=lambda o: (
                _complexity_rank(str(o.get("adoption_effort", "high"))),
                _impact_rank(str(o.get("impact", "low"))),
                _suggestion_name(o).lower(),
            ),
        )

        grouped_by_complexity: dict[str, list[dict[str, Any]]] = {
            "low": [],
            "medium": [],
            "high": [],
        }
        for opp in sorted_opportunities:
            grouped_by_complexity[str(opp.get("adoption_effort", "high"))].append(opp)

        opportunities_existing_tools = [opp for opp in sorted_opportunities if opp.get("available_tools")]
        opportunities_new_tools = [opp for opp in sorted_opportunities if not opp.get("available_tools")]

        pain_points = _extract_pain_points(raw_answers_summary, sorted_opportunities)

        # Relatorio completo
        lines_complete: list[str] = []
        lines_complete.append(f"# Relatório do projeto {project_name}")
        lines_complete.append("---")
        lines_complete.append("")
        lines_complete.append("## Resumo do projeto:")
        lines_complete.append(_build_project_summary_text(project_name, raw_answers_summary, pain_points))
        lines_complete.append("")
        lines_complete.append("### Descricao clara das dores identificadas:")
        if pain_points:
            for pain in pain_points:
                lines_complete.append(f"- {pain}")
        else:
            lines_complete.append("- Nao foram identificadas dores relevantes com as evidencias coletadas.")

        lines_complete.append("")
        lines_complete.append("<br/>")
        lines_complete.append("")
        lines_complete.append("---")
        lines_complete.append("")
        lines_complete.append("# Oportunidades encontradas")
        lines_complete.append("")
        lines_complete.append(
            f"{total_opportunities} Oportunidades Encontradas | "
            f"{opportunities_with_tools} Oportunidades de Uso de Ferramentas Já Existentes | "
            f"{opportunities_to_create} Oportunidades de Criação de Novas Ferramentas"
        )
        lines_complete.append("")
        lines_complete.append("## Índice de oportunidades")
        lines_complete.append("")
        if sorted_opportunities:
            for idx, opp in enumerate(sorted_opportunities, start=1):
                lines_complete.append(f"{idx}. {_suggestion_name(opp)}")
        else:
            lines_complete.append("Nenhuma oportunidade encontrada.")

        lines_complete.append("")
        lines_complete.append("#####")
        lines_complete.append("")
        lines_complete.append("### Oportunidades para Tools já existentes no catálogo")
        lines_complete.append("####")
        lines_complete.append("")
        if opportunities_existing_tools:
            for idx, opp in enumerate(opportunities_existing_tools, start=1):
                lines_complete.append(f"{idx}. **{_suggestion_name(opp)}:**")
                for suggestion in _tool_suggestions(opp):
                    lines_complete.append(f"<br/>- {_clean_tool_name_for_compact_list(suggestion)}")
        else:
            lines_complete.append("Nenhuma oportunidade encontrada para uso de tools já existentes.")

        lines_complete.append("")
        lines_complete.append("### Oportunidades para criação de Tools novas")
        lines_complete.append("####")
        lines_complete.append("")
        if opportunities_new_tools:
            for idx, opp in enumerate(opportunities_new_tools, start=1):
                lines_complete.append(f"{idx}. **{_suggestion_name(opp)}**")
        else:
            lines_complete.append("Nenhuma oportunidade encontrada para criação de tools novas.")

        lines_complete.append("")
        lines_complete.append("<br/>")
        lines_complete.append("")
        lines_complete.append("---")
        lines_complete.append("")
        lines_complete.append("# Detalhamento das Oportunidades")
        lines_complete.append("")
        lines_complete.append("")

        opportunity_counter = 0
        for level in ["low", "medium", "high"]:
            opportunities_in_level = grouped_by_complexity[level]
            if not opportunities_in_level:
                continue

            for opp in opportunities_in_level:
                opportunity_counter += 1
                name = _suggestion_name(opp)
                process = _label_dimension(str(opp.get("dimension", "processo")))
                impact = str(opp.get("impact", "medium"))
                effort = str(opp.get("adoption_effort", "medium"))
                roi = _estimate_roi(impact=impact, adoption_effort=effort)
                complexity = _label_complexity(effort)
                summary = str(opp.get("summary", "")).strip()
                if not summary:
                    summary = _build_opportunity_summary(opp, process)

                lines_complete.append(f"## Oportunidade {opportunity_counter} - {name}")
                lines_complete.append("")
                lines_complete.append("**Nome:**")
                lines_complete.append(name)
                lines_complete.append("")
                lines_complete.append("**Processo:**")
                lines_complete.append(process)
                lines_complete.append("")
                lines_complete.append("**ROI:**")
                lines_complete.append(roi)
                lines_complete.append("")
                lines_complete.append("**Complexidade:**")
                lines_complete.append(complexity)
                lines_complete.append("")
                lines_complete.append("**Resumo:**")
                lines_complete.append(summary)
                lines_complete.append("")
                lines_complete.append("**Sugestões de ferramentas:**")
                for suggestion in _tool_suggestions(opp):
                    lines_complete.append(f"- {suggestion}")
                lines_complete.append("")
                lines_complete.append("<br/>")
                lines_complete.append("")

        lines_complete.append("---")
        lines_complete.append("")
        lines_complete.append("# Próximos Passos Sugeridos:")
        lines_complete.append("- Validar as oportunidades com as liderancas de Engenharia e QS.")
        lines_complete.append("- Selecionar 1 oportunidade de baixa complexidade para piloto de 2 a 4 semanas.")
        lines_complete.append("- Definir indicadores de sucesso (tempo, qualidade, retrabalho, throughput).")
        lines_complete.append("- Planejar rollout progressivo das oportunidades de media e alta complexidade.")
        lines_complete.append("- Estabelecer governanca de dados, seguranca e ownership operacional.")

        # Relatorio resumido
        lines_resumido: list[str] = []
        lines_resumido.append(f"# Relatório do projeto {project_name}")
        lines_resumido.append("---")
        lines_resumido.append("")
        lines_resumido.append("## Resumo do projeto:")
        lines_resumido.append(_build_project_summary_text(project_name, raw_answers_summary, pain_points))
        lines_resumido.append("")
        lines_resumido.append("")
        lines_resumido.append("### Maiores dores do projeto:")
        lines_resumido.append(_build_pain_paragraph(pain_points))

        lines_resumido.append("")
        lines_resumido.append("<br/>")
        lines_resumido.append("")
        lines_resumido.append("---")
        lines_resumido.append("")
        lines_resumido.append("# Oportunidades encontradas")
        lines_resumido.append("")
        lines_resumido.append(
            f"{total_opportunities} Oportunidades Encontradas | "
            f"{opportunities_with_tools} Oportunidades de Uso de Ferramentas Já Existentes | "
            f"{opportunities_to_create} Oportunidades de Criação de Novas Ferramentas"
        )
        lines_resumido.append("")
        lines_resumido.append("#####")
        lines_resumido.append("")
        lines_resumido.append("<br/>")
        lines_resumido.append("")
        lines_resumido.append("### Oportunidades para Tools já existentes no catálogo")
        lines_resumido.append("")
        lines_resumido.append("####")
        lines_resumido.append("")

        if opportunities_existing_tools:
            for idx, opp in enumerate(opportunities_existing_tools, start=1):
                name = _suggestion_name(opp)
                process = _label_dimension(str(opp.get("dimension", "processo")))
                compact_summary = _build_resumido_opportunity_summary(opp, process)
                lines_resumido.append(f"**{idx} - {name}:**")
                lines_resumido.append(f"<br/>{compact_summary} **Tools:**")
                for suggestion in _tool_suggestions(opp):
                    lines_resumido.append(f"<br/>- {_clean_tool_name_for_compact_list(suggestion)}")
                lines_resumido.append("")
        else:
            lines_resumido.append("Nenhuma oportunidade encontrada para uso de tools já existentes.")
            lines_resumido.append("")

        lines_resumido.append("<br/>")
        lines_resumido.append("")
        lines_resumido.append("### Oportunidades para criação de Tools novas")
        lines_resumido.append("####")
        lines_resumido.append("")
        if opportunities_new_tools:
            for idx, opp in enumerate(opportunities_new_tools, start=1):
                name = _suggestion_name(opp)
                process = _label_dimension(str(opp.get("dimension", "processo")))
                compact_summary = _build_resumido_opportunity_summary(opp, process)
                lines_resumido.append(f"**{idx} - {name}:**")
                lines_resumido.append(f"<br/>{compact_summary}")
                lines_resumido.append("")
        else:
            lines_resumido.append("Nenhuma oportunidade encontrada para criação de tools novas.")
            lines_resumido.append("")

        lines_resumido.append("<br/>")
        lines_resumido.append("")
        lines_resumido.append("---")
        lines_resumido.append("")
        lines_resumido.append("# Próximos Passos Sugeridos:")
        lines_resumido.append(_build_resumido_next_steps_paragraph())

        report_content_complete = "\n".join(lines_complete).strip() + "\n"
        report_content_resumido = "\n".join(lines_resumido).strip() + "\n"

        report_path_complete.write_text(report_content_complete, encoding="utf-8")
        report_path_resumido.write_text(report_content_resumido, encoding="utf-8")

        return json.dumps(
            {
                "relatorio_completo": str(report_path_complete.resolve()),
                "relatorio_resumido": str(report_path_resumido.resolve()),
                "data": current_date,
                "projeto": safe_project_name,
                "gerado_em": current_datetime,
                "usuario": resolved_user_name,
            },
            ensure_ascii=False,
        )

    except Exception as exc:
        raise RuntimeError(f"Falha ao gerar o relatorio: {exc}") from exc
