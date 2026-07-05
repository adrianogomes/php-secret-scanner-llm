from __future__ import annotations

from collections import Counter, defaultdict
from html import escape
from importlib.resources import files
from pathlib import Path

from php_secret_scanner_llm.scanner import Finding


SUPPORTED_REPORT_EXTENSIONS = {".md", ".html"}


def generate_report(
    findings: list[Finding],
    analyzed_path: Path,
    output_path: Path,
) -> str:
    """
    Gera o relatório no formato adequado com base na extensão do arquivo de saída.
    """
    suffix = output_path.suffix.lower()

    if suffix == ".md":
        return generate_markdown_report(
            findings=findings,
            analyzed_path=analyzed_path,
        )

    if suffix == ".html":
        return generate_html_report(
            findings=findings,
            analyzed_path=analyzed_path,
        )

    raise ValueError(f"Formato de relatório não suportado: {suffix}")


def write_report(content: str, output_path: Path) -> None:
    """
    Escreve o relatório em disco.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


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


def generate_html_report(
    findings: list[Finding],
    analyzed_path: Path,
) -> str:
    """
    Gera o conteúdo do relatório HTML.
    """
    total_findings = len(findings)
    findings_by_file = group_findings_by_file(findings)
    category_counter = Counter(finding.category for finding in findings)

    status_class = "status-warning" if findings else "status-ok"
    status_text = (
        "Possíveis segredos expostos foram identificados."
        if findings
        else "Nenhum indício de segredo exposto foi identificado."
    )

    summary_cards = [
        build_summary_card("Caminho analisado", format_path(analyzed_path)),
        build_summary_card("Total de achados", str(total_findings)),
        build_summary_card("Arquivos com achados", str(len(findings_by_file))),
    ]

    category_summary = build_category_summary(category_counter)

    if findings:
        findings_sections = "\n".join(
            build_html_file_section(file_path, file_findings)
            for file_path, file_findings in findings_by_file.items()
        )
    else:
        findings_sections = """
        <section class="empty-state">
            <h2>Nenhum segredo encontrado</h2>
            <p>
                Não foram identificados indícios de segredos expostos nos arquivos analisados.
            </p>
        </section>
        """

    css = load_report_css()

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <title>Relatório de Segredos Expostos</title>
    <style>
        {css}
    </style>
</head>
<body>
    <main>
        <header>
            <h1>Relatório de Segredos Expostos</h1>
            <p>Relatório gerado pela ferramenta PHP Secret Scanner LLM.</p>
        </header>

        <div class="status {status_class}">
            {escape(status_text)}
        </div>

        <div class="summary">
            {"".join(summary_cards)}
        </div>

        {category_summary}

        {findings_sections}

        <p class="footer">
            Os trechos identificados foram sanitizados para evitar a exposição integral de valores sensíveis.
        </p>
    </main>
</body>
</html>
"""

def load_report_css() -> str:
    """
    Carrega o CSS utilizado no relatório HTML.
    """
    return files("php_secret_scanner_llm.assets").joinpath("report.css").read_text(
        encoding="utf-8"
    )

def build_summary_card(label: str, value: str) -> str:
    """
    Monta um card de resumo para o relatório HTML.
    """
    return f"""
    <div class="card">
        <div class="label">{escape(label)}</div>
        <div class="value">{escape(value)}</div>
    </div>
    """


def build_category_summary(category_counter: Counter[str]) -> str:
    """
    Monta o resumo por categoria para o relatório HTML.
    """
    if not category_counter:
        return ""

    items = "\n".join(
        f"<li><strong>{escape(category)}</strong>: {count}</li>"
        for category, count in category_counter.most_common()
    )

    return f"""
    <section>
        <h2>Resumo por categoria</h2>
        <ul class="category-list">
            {items}
        </ul>
    </section>
    """


def build_html_file_section(
    file_path: Path,
    file_findings: list[Finding],
) -> str:
    """
    Monta a seção HTML de achados por arquivo.
    """
    rows = "\n".join(
        build_html_finding_row(finding)
        for finding in sorted(file_findings, key=lambda item: item.line_number)
    )

    return f"""
    <section>
        <h2>Arquivo analisado: <code>{escape(format_path(file_path))}</code></h2>

        <table>
            <thead>
                <tr>
                    <th>Linha</th>
                    <th>Categoria</th>
                    <th>Trecho sanitizado</th>
                    <th>Justificativa</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </section>
    """


def build_html_finding_row(finding: Finding) -> str:
    """
    Monta uma linha da tabela de achados no relatório HTML.
    """
    return f"""
    <tr>
        <td class="line">{finding.line_number}</td>
        <td class="category">{escape(finding.category)}</td>
        <td><code>{escape(finding.sanitized_snippet)}</code></td>
        <td>{escape(finding.justification)}</td>
    </tr>
    """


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