from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated

import typer
from dotenv import load_dotenv
from rich.console import Console

from php_secret_scanner_llm.report import generate_report, write_report
from php_secret_scanner_llm.scanner import collect_php_files, scan_path

app = typer.Typer(
    help="Ferramenta CLI para detecção de possíveis segredos expostos em arquivos PHP.",
    no_args_is_help=True,
    add_completion=False,
)

console = Console()


def _validate_input_path(input_path: Path, recursive: bool) -> None:
    if not input_path.exists():
        raise typer.BadParameter(f"O caminho informado não existe: {input_path}")

    if input_path.is_file() and input_path.suffix.lower() != ".php":
        raise typer.BadParameter("O arquivo de entrada deve ter extensão .php")

    if input_path.is_dir():
        pattern = "**/*.php" if recursive else "*.php"
        php_files = list(input_path.glob(pattern))

        if not php_files:
            raise typer.BadParameter(
                "O diretório informado não contém arquivos .php "
                "considerando a configuração atual de busca."
            )


def _validate_output_path(output_path: Path) -> None:
    if output_path.exists() and output_path.is_dir():
        raise typer.BadParameter("O caminho de saída não pode ser um diretório.")

    if output_path.suffix.lower() not in {".md", ".html"}:
        raise typer.BadParameter(
            "O relatório de saída deve ter extensão .md ou .html"
        )

def _validate_llm_provider(provider: str) -> None:
    supported_providers = {"mock", "disabled", "openai"}

    if provider not in supported_providers:
        raise typer.BadParameter(
            "Provedor de LLM inválido. "
            "Use um dos valores: mock, disabled ou openai."
        )


def _default_model_for_provider(provider: str) -> str:
    if provider == "openai":
        return "gpt-5.5"

    return "mock-model"


def _resolve_llm_config(
    llm_provider: str | None,
    llm_model: str | None,
) -> tuple[str, str]:
    selected_provider = (
        llm_provider
        or os.getenv("LLM_PROVIDER")
        or "mock"
    ).strip().lower()

    _validate_llm_provider(selected_provider)

    selected_model = (
        llm_model
        or os.getenv("LLM_MODEL")
        or _default_model_for_provider(selected_provider)
    ).strip()

    if selected_provider == "openai" and selected_model == "mock-model":
        selected_model = _default_model_for_provider(selected_provider)

    return selected_provider, selected_model

@app.command()
def main(
    input_path: Annotated[
        Path,
        typer.Argument(
            help="Arquivo PHP ou diretório contendo arquivos PHP a serem analisados.",
        ),
    ],
    output: Annotated[
        Path,
        typer.Option(
            "--output",
            "-o",
            help="Caminho do relatório de saída. Formatos suportados: .md e .html.",
        ),
    ],
    llm_provider: Annotated[
        str | None,
        typer.Option(
            "--llm-provider",
            help="Provedor de LLM. Exemplo: mock, openai, gemini, anthropic ou ollama.",
        ),
    ] = None,
    llm_model: Annotated[
        str | None,
        typer.Option(
            "--llm-model",
            help="Modelo de LLM a ser utilizado.",
        ),
    ] = None,
    recursive: Annotated[
        bool,
        typer.Option(
            "--recursive/--no-recursive",
            help="Busca arquivos PHP recursivamente quando a entrada for um diretório.",
        ),
    ] = True,
    verbose: Annotated[
        bool,
        typer.Option(
            "--verbose",
            "-v",
            help="Exibe informações detalhadas durante a execução.",
        ),
    ] = False,
    llm_prompt_log: Annotated[
        Path | None,
        typer.Option(
            "--llm-prompt-log",
            help=(
                "Caminho do arquivo JSONL para registrar os prompts sanitizados "
                "preparados/enviados à LLM."
            ),
        ),
    ] = None,
) -> None:
    """
    Executa a análise de arquivos PHP em busca de possíveis segredos expostos.
    """
    load_dotenv()

    _validate_input_path(input_path, recursive)
    _validate_output_path(output)

    selected_provider, selected_model = _resolve_llm_config(
        llm_provider=llm_provider,
        llm_model=llm_model,
    )

    if verbose:
        console.print("[bold]Configuração da execução:[/bold]")
        console.print(f"- Entrada: {input_path}")
        console.print(f"- Saída: {output}")
        console.print(f"- LLM provider: {selected_provider}")
        console.print(f"- LLM model: {selected_model}")
        console.print(f"- Busca recursiva: {recursive}")
        console.print(f"- Log de prompts da LLM: {llm_prompt_log or 'desativado'}")

    if selected_provider == "disabled":
        console.print(
            "[yellow]Aviso: uso de LLM desativado. "
            "A análise usará apenas heurísticas.[/yellow]"
        )

    if selected_provider == "openai" and not (
        os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    ):
        console.print(
            "[yellow]Aviso: provedor OpenAI selecionado, mas nenhuma chave foi encontrada "
            "em LLM_API_KEY ou OPENAI_API_KEY. "
            "A ferramenta continuará com heurísticas e fallback local.[/yellow]"
        )

    analyzed_files = collect_php_files(
        input_path=input_path,
        recursive=recursive,
    )

    findings = scan_path(
        input_path=input_path,
        recursive=recursive,
        llm_provider=selected_provider,
        llm_model=selected_model,
        prompt_log_path=llm_prompt_log,
    )

    report_content = generate_report(
        findings=findings,
        analyzed_path=input_path,
        output_path=output,
        analyzed_files=analyzed_files,
        llm_provider=selected_provider,
        llm_model=selected_model,
    )

    write_report(
        content=report_content,
        output_path=output,
    )

    console.print(
        f"[green]Relatório gerado com sucesso:[/green] {output}"
    )

    if llm_prompt_log is not None:
        console.print(
            f"[blue]Log de prompts da LLM:[/blue] {llm_prompt_log}"
        )

    if findings:
        console.print(
            f"[yellow]{len(findings)} possível(is) segredo(s) exposto(s) identificado(s).[/yellow]"
        )
    else:
        console.print(
            "[green]Nenhum indício de segredo exposto foi identificado.[/green]"
        )