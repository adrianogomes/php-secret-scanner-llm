"""
Módulo responsável pela geração do relatório Markdown.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from php_secret_scanner_llm.scanner import Finding


def generate_markdown_report(
    findings: list[Finding],
    analyzed_path: Path,
) -> str:
    """
    Gera o conteúdo do relatório Markdown.
    """
    lines: list[str] = [
        "# Relatório de Segredos Expostos",
        "",
        f"**Caminho analisado:** `{format_path(analyzed_path)}`",
        "",
    ]

    if not findings:
        lines.extend(
            [
                "Não foram identificados indícios de segredos expostos nos arquivos analisados.",
                "",
            ]
        )
        return "\n".join(lines)

    findings_by_file = group_findings_by_file(findings)

    for file_path, file_findings in findings_by_file.items():
        lines.extend(
            [
                f"## Arquivo analisado: `{format_path(file_path)}`",
                "",
                "| Linha | Categoria | Trecho sanitizado | Justificativa |",
                "|------:|-----------|-------------------|---------------|",
            ]
        )

        for finding in sorted(file_findings, key=lambda item: item.line_number):
            lines.append(
                "| "
                f"{finding.line_number} | "
                f"{escape_markdown_cell(finding.category)} | "
                f"`{escape_markdown_cell(finding.sanitized_snippet)}` | "
                f"{escape_markdown_cell(finding.justification)} |"
            )

        lines.append("")

    return "\n".join(lines)


def write_markdown_report(content: str, output_path: Path) -> None:
    """
    Escreve o relatório Markdown em disco.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def group_findings_by_file(findings: list[Finding]) -> dict[Path, list[Finding]]:
    """
    Agrupa achados por arquivo.
    """
    grouped_findings: dict[Path, list[Finding]] = defaultdict(list)

    for finding in findings:
        grouped_findings[finding.file_path].append(finding)

    return dict(sorted(grouped_findings.items(), key=lambda item: str(item[0])))


def format_path(path: Path) -> str:
    """
    Formata o caminho para exibição no relatório.
    """
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def escape_markdown_cell(value: str) -> str:
    """
    Escapa caracteres que poderiam quebrar a tabela Markdown.
    """
    return (
        value.replace("|", r"\|")
        .replace("\n", " ")
        .replace("\r", " ")
        .strip()
    )