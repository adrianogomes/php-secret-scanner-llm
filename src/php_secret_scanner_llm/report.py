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
    analyzed_files: list[Path] | None = None,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
) -> str:
    """
    Gera o relatório no formato adequado com base na extensão do arquivo de saída.
    """
    suffix = output_path.suffix.lower()

    if suffix == ".md":
        return generate_markdown_report(
            findings=findings,
            analyzed_path=analyzed_path,
            analyzed_files=analyzed_files,
            llm_provider=llm_provider,
            llm_model=llm_model,
        )

    if suffix == ".html":
        return generate_html_report(
            findings=findings,
            analyzed_path=analyzed_path,
            analyzed_files=analyzed_files,
            llm_provider=llm_provider,
            llm_model=llm_model,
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
    analyzed_files: list[Path] | None = None,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
) -> str:
    """
    Gera o conteúdo do relatório Markdown.
    """
    all_analyzed_files = normalize_analyzed_files(
        analyzed_files=analyzed_files,
        findings=findings,
    )
    findings_by_file = group_findings_by_file(findings)
    files_without_findings = get_files_without_findings(
        analyzed_files=all_analyzed_files,
        findings_by_file=findings_by_file,
    )

    lines: list[str] = [
        "# Relatório de Segredos Expostos",
        "",
        "## Resumo geral",
        "",
        f"- **Caminho analisado:** `{format_path(analyzed_path)}`",
        f"- **Provedor de LLM:** `{llm_provider}`",
        f"- **Modelo de LLM:** `{llm_model}`",
        f"- **Arquivos PHP analisados:** {len(all_analyzed_files)}",
        f"- **Arquivos com achados:** {len(findings_by_file)}",
        f"- **Arquivos sem achados:** {len(files_without_findings)}",
        f"- **Total de achados:** {len(findings)}",
        "",
    ]

    lines.extend(
        [
            "## Arquivos analisados sem achados",
            "",
        ]
    )

    if files_without_findings:
        for file_path in files_without_findings:
            lines.append(f"- `{format_path(file_path)}`")
    else:
        lines.append("Nenhum arquivo sem achados.")

    lines.append("")

    lines.extend(
        [
            "## Arquivos analisados com achados",
            "",
        ]
    )

    if not findings:
        lines.extend(
            [
                "Não foram identificados indícios de segredos expostos nos arquivos analisados.",
                "",
            ]
        )
        return "\n".join(lines)

    for file_path, file_findings in findings_by_file.items():
        lines.extend(
            [
                f"### Arquivo: `{format_path(file_path)}`",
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
    analyzed_files: list[Path] | None = None,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
) -> str:
    """
    Gera o conteúdo do relatório HTML.
    """
    total_findings = len(findings)
    all_analyzed_files = normalize_analyzed_files(
        analyzed_files=analyzed_files,
        findings=findings,
    )
    findings_by_file = group_findings_by_file(findings)
    files_without_findings = get_files_without_findings(
        analyzed_files=all_analyzed_files,
        findings_by_file=findings_by_file,
    )
    category_counter = Counter(finding.category for finding in findings)

    status_class = "status-warning" if findings else "status-ok"
    status_text = (
        "Possíveis segredos expostos foram identificados."
        if findings
        else "Nenhum indício de segredo exposto foi identificado."
    )

    summary_cards = [
        build_summary_card("Caminho analisado", format_path(analyzed_path)),
        build_summary_card("Provedor de LLM", llm_provider),
        build_summary_card("Modelo de LLM", llm_model),
        build_summary_card("Arquivos PHP analisados", str(len(all_analyzed_files))),
        build_summary_card("Total de achados", str(total_findings)),
        build_summary_card("Arquivos com achados", str(len(findings_by_file))),
        build_summary_card("Arquivos sem achados", str(len(files_without_findings))),
    ]

    category_summary = build_category_summary(category_counter)

    files_without_findings_section = build_files_without_findings_section(
        files_without_findings
    )

    files_with_findings_section = build_files_with_findings_section(
        findings_by_file
    )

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

        {files_without_findings_section}

        {files_with_findings_section}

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
    Monta o bloco HTML de achados de um arquivo.
    """
    rows = "\n".join(
        build_html_finding_row(finding)
        for finding in sorted(file_findings, key=lambda item: item.line_number)
    )

    return f"""
    <article class="file-finding-card">
        <h3>Arquivo: <code>{escape(format_path(file_path))}</code></h3>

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
    </article>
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

def normalize_analyzed_files(
    analyzed_files: list[Path] | None,
    findings: list[Finding],
) -> list[Path]:
    """
    Normaliza a lista de arquivos analisados.

    Caso a lista não seja informada, usa os arquivos presentes nos achados.
    """
    if analyzed_files:
        files = analyzed_files
    else:
        files = [finding.file_path for finding in findings]

    return sorted(dict.fromkeys(files), key=lambda path: str(path))


def get_files_without_findings(
    analyzed_files: list[Path],
    findings_by_file: dict[Path, list[Finding]],
) -> list[Path]:
    """
    Retorna os arquivos analisados que não tiveram achados.
    """
    files_with_findings = set(findings_by_file.keys())

    return [
        file_path
        for file_path in analyzed_files
        if file_path not in files_with_findings
    ]


def build_files_without_findings_section(files_without_findings: list[Path]) -> str:
    """
    Monta a seção HTML de arquivos analisados sem achados.
    """
    if not files_without_findings:
        return """
        <section class="section-group section-group-ok">
            <div class="section-heading">
                <span class="section-label section-label-ok">Sem achados</span>
                <h2>Arquivos analisados sem achados</h2>
            </div>
            <p>Todos os arquivos analisados apresentaram algum achado ou nenhum arquivo foi analisado sem achados.</p>
        </section>
        """

    items = "\n".join(
        f"<li><code>{escape(format_path(file_path))}</code></li>"
        for file_path in files_without_findings
    )

    return f"""
    <section class="section-group section-group-ok">
        <div class="section-heading">
            <span class="section-label section-label-ok">Sem achados</span>
            <h2>Arquivos analisados sem achados</h2>
        </div>

        <p class="section-intro">
            Os arquivos abaixo foram analisados, mas não apresentaram indícios
            de segredos expostos.
        </p>

        <ul class="category-list">
            {items}
        </ul>
    </section>
    """

def build_files_with_findings_section(
    findings_by_file: dict[Path, list[Finding]],
) -> str:
    """
    Monta a seção HTML de arquivos analisados com achados.
    """
    if not findings_by_file:
        return """
        <section class="section-group section-group-warning">
            <div class="section-heading">
                <span class="section-label section-label-warning">Com achados</span>
                <h2>Arquivos analisados com achados</h2>
            </div>
            <p>Nenhum arquivo analisado apresentou indícios de segredos expostos.</p>
        </section>
        """

    file_sections = "\n".join(
        build_html_file_section(file_path, file_findings)
        for file_path, file_findings in findings_by_file.items()
    )

    return f"""
    <section class="section-group section-group-warning">
        <div class="section-heading">
            <span class="section-label section-label-warning">Com achados</span>
            <h2>Arquivos analisados com achados</h2>
        </div>

        <p class="section-intro">
            Os arquivos abaixo apresentaram possíveis segredos expostos.
            Os valores foram mascarados no relatório.
        </p>

        {file_sections}
    </section>
    """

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