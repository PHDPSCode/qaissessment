from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from report_generator import generate_assessment_report


mcp = FastMCP("assessment_agent", log_level="WARNING")


@mcp.tool(
    name="initialize_session",
    description="Inicializa a sessao MCP para confirmar disponibilidade do servidor.",
)
def initialize_session() -> str:
    """Inicializa a sessao MCP para confirmar disponibilidade do servidor."""
    return "assessment_agent_mcp_ready"


def _parse_opportunities(opportunities: Any) -> list[dict[str, Any]]:
    try:
        if isinstance(opportunities, str):
            parsed = json.loads(opportunities)
        else:
            parsed = opportunities

        if not isinstance(parsed, list):
            raise ValueError("'opportunities' deve ser uma lista.")

        normalized: list[dict[str, Any]] = []
        for item in parsed:
            if not isinstance(item, dict):
                raise ValueError("Cada item de 'opportunities' deve ser um objeto JSON.")
            normalized.append(item)

        return normalized

    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON invalido em 'opportunities': {exc}") from exc


def _parse_raw_answers_summary(raw_answers_summary: Any) -> Any:
    try:
        if isinstance(raw_answers_summary, str):
            return raw_answers_summary
        return raw_answers_summary
    except Exception as exc:
        raise ValueError(f"Falha ao processar 'raw_answers_summary': {exc}") from exc


@mcp.tool(
    name="generate_report",
    description="Gera dois relatorios de assessment em Markdown (completo e resumido) com base no contexto do projeto e oportunidades mapeadas.",
)
def generate_report(
    project_name: str,
    opportunities: Any,
    raw_answers_summary: Any,
    user_name: str | None = None,
) -> str:
    """Gera dois relatorios de assessment em Markdown (completo e resumido) com base no contexto do projeto e oportunidades mapeadas."""
    try:
        normalized_project_name = (project_name or "").strip()
        if not normalized_project_name:
            raise ValueError("'project_name' e obrigatorio.")

        normalized_opportunities = _parse_opportunities(opportunities)
        normalized_summary = _parse_raw_answers_summary(raw_answers_summary)

        return generate_assessment_report(
            project_name=normalized_project_name,
            opportunities=normalized_opportunities,
            raw_answers_summary=normalized_summary,
            user_name=user_name,
        )

    except Exception as exc:
        return f"ERROR: {exc}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
