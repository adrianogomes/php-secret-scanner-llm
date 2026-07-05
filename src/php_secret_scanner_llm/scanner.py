"""
Módulo responsável pela análise de arquivos PHP.

No MVP, este módulo concentrará:
- leitura de arquivos;
- heurísticas simples;
- identificação de linhas suspeitas;
- sanitização básica dos achados.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from php_secret_scanner_llm.llm import classify_with_llm


@dataclass(frozen=True)
class Finding:
    file_path: Path
    line_number: int
    category: str
    sanitized_snippet: str
    justification: str


SENSITIVE_NAME_PATTERN = re.compile(
    r"""
    password
    |passwd
    |pwd
    |senha
    |secret
    |token
    |api[_-]?key
    |apikey
    |access[_-]?key
    |auth[_-]?token
    |db[_-]?pass
    |database[_-]?password
    |client[_-]?secret
    """,
    re.IGNORECASE | re.VERBOSE,
)

ASSIGNMENT_WITH_LITERAL_PATTERN = re.compile(
    r"""
    (?P<context>[^=;\n]{0,120})
    =
    \s*
    (?P<quote>['"])
    (?P<value>[^'"]{4,})
    (?P=quote)
    """,
    re.IGNORECASE | re.VERBOSE,
)

PRIVATE_KEY_PATTERN = re.compile(
    r"-----BEGIN\s+(RSA\s+|DSA\s+|EC\s+|OPENSSH\s+)?PRIVATE\s+KEY-----",
    re.IGNORECASE,
)

BEARER_TOKEN_PATTERN = re.compile(
    r"Bearer\s+[A-Za-z0-9._\-]{10,}",
    re.IGNORECASE,
)

AWS_ACCESS_KEY_PATTERN = re.compile(
    r"\bAKIA[0-9A-Z]{16}\b",
    re.IGNORECASE,
)

CONNECTION_STRING_PATTERN = re.compile(
    r"""
    (?:
        mysql
        |pgsql
        |postgres
        |postgresql
        |mongodb
        |redis
    )
    ://
    [^:\s/]+
    :
    [^@\s]+
    @
    """,
    re.IGNORECASE | re.VERBOSE,
)


def scan_path(
    input_path: Path,
    recursive: bool = True,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
    prompt_log_path: Path | None = None,
) -> list[Finding]:
    """
    Analisa um arquivo PHP ou diretório contendo arquivos PHP.

    Retorna uma lista de achados identificados.
    """
    php_files = collect_php_files(input_path, recursive=recursive)

    findings: list[Finding] = []

    for php_file in php_files:
        findings.extend(
        scan_file(
            php_file,
            llm_provider=llm_provider,
            llm_model=llm_model,
            prompt_log_path=prompt_log_path,
        )
)

    return findings


def collect_php_files(input_path: Path, recursive: bool = True) -> list[Path]:
    """
    Coleta arquivos PHP a partir de um arquivo ou diretório.
    """
    if input_path.is_file():
        return [input_path]

    pattern = "**/*.php" if recursive else "*.php"

    return sorted(
        path
        for path in input_path.glob(pattern)
        if path.is_file() and path.suffix.lower() == ".php"
    )


def scan_file(
    file_path: Path,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
    prompt_log_path: Path | None = None,
) -> list[Finding]:
    """
    Analisa um arquivo PHP linha a linha.
    """
    findings: list[Finding] = []

    content = file_path.read_text(encoding="utf-8", errors="replace")

    for line_number, line in enumerate(content.splitlines(), start=1):
        findings.extend(
            scan_line(
                file_path=file_path,
                line_number=line_number,
                line=line,
                llm_provider=llm_provider,
                llm_model=llm_model,
                prompt_log_path=prompt_log_path,
            )
        )

    return _deduplicate_findings(findings)


def scan_line(
    file_path: Path,
    line_number: int,
    line: str,
    llm_provider: str = "mock",
    llm_model: str = "mock-model",
    prompt_log_path: Path | None = None,
) -> list[Finding]:
    """
    Analisa uma única linha de código PHP.
    """
    findings: list[Finding] = []
    stripped_line = line.strip()

    if not stripped_line:
        return findings

    if PRIVATE_KEY_PATTERN.search(stripped_line):
        findings.append(
            Finding(
                file_path=file_path,
                line_number=line_number,
                category="Chave privada",
                sanitized_snippet=sanitize_line(stripped_line),
                justification=(
                    "A linha contém marcador típico de chave privada embutida no código."
                ),
            )
        )
        return findings

    if CONNECTION_STRING_PATTERN.search(stripped_line):
        findings.append(
            Finding(
                file_path=file_path,
                line_number=line_number,
                category="String de conexão com credencial",
                sanitized_snippet=sanitize_line(stripped_line),
                justification=(
                    "A linha aparenta conter uma string de conexão com usuário e senha "
                    "diretamente no código."
                ),
            )
        )

    if BEARER_TOKEN_PATTERN.search(stripped_line):
        findings.append(
            Finding(
                file_path=file_path,
                line_number=line_number,
                category="Token",
                sanitized_snippet=sanitize_line(stripped_line),
                justification=(
                    "A linha contém padrão compatível com token Bearer definido diretamente "
                    "no código."
                ),
            )
        )

    if AWS_ACCESS_KEY_PATTERN.search(stripped_line):
        findings.append(
            Finding(
                file_path=file_path,
                line_number=line_number,
                category="Chave de acesso",
                sanitized_snippet=sanitize_line(stripped_line),
                justification=(
                    "A linha contém padrão compatível com chave de acesso de serviço externo."
                ),
            )
        )

    for match in ASSIGNMENT_WITH_LITERAL_PATTERN.finditer(stripped_line):
        context = match.group("context")
        value = match.group("value")

        if not SENSITIVE_NAME_PATTERN.search(context):
            continue

        sanitized_snippet = sanitize_assignment_value(
            stripped_line,
            value,
        )

        llm_result = classify_with_llm(
            sanitized_snippet,
            provider=llm_provider,
            model=llm_model,
            variable_context=context.strip(),
            file_path=str(file_path),
            line_number=line_number,
            prompt_log_path=prompt_log_path,
        )

        category = str(llm_result["category"])
        justification = str(llm_result["justification"])

        if not bool(llm_result["is_secret"]):
            category = classify_by_context(context)
            justification = (
                "A variável ou chave de configuração possui nome sensível e recebe "
                "um valor literal diretamente no código."
            )

        findings.append(
            Finding(
                file_path=file_path,
                line_number=line_number,
                category=category,
                sanitized_snippet=sanitized_snippet,
                justification=justification,
            )
        )

    return _deduplicate_findings(findings)


def classify_by_context(context: str) -> str:
    """
    Classifica o achado com base no nome da variável ou chave de configuração.
    """
    normalized_context = context.lower()

    if any(term in normalized_context for term in ["password", "passwd", "pwd", "senha"]):
        return "Senha/Credencial"

    if any(term in normalized_context for term in ["apikey", "api_key", "api-key"]):
        return "Chave de API"

    if "token" in normalized_context:
        return "Token"

    if "secret" in normalized_context:
        return "Secret"

    return "Valor sensível hardcoded"


def sanitize_assignment_value(line: str, value: str) -> str:
    """
    Mascara o valor literal identificado em uma atribuição.
    """
    masked_value = mask_value(value)
    return line.replace(value, masked_value, 1)


def sanitize_line(line: str) -> str:
    """
    Sanitiza padrões sensíveis conhecidos em uma linha.
    """
    sanitized = line

    sanitized = PRIVATE_KEY_PATTERN.sub(
        "-----BEGIN **** PRIVATE KEY-----",
        sanitized,
    )

    sanitized = BEARER_TOKEN_PATTERN.sub(
        "Bearer ****",
        sanitized,
    )

    sanitized = AWS_ACCESS_KEY_PATTERN.sub(
        "AKIA****",
        sanitized,
    )

    sanitized = CONNECTION_STRING_PATTERN.sub(
        lambda match: mask_connection_string_prefix(match.group(0)),
        sanitized,
    )

    for match in ASSIGNMENT_WITH_LITERAL_PATTERN.finditer(sanitized):
        value = match.group("value")
        sanitized = sanitized.replace(value, mask_value(value), 1)

    return sanitized


def mask_connection_string_prefix(value: str) -> str:
    """
    Mascara parcialmente uma string de conexão que contenha usuário e senha.
    """
    if "://" not in value or "@" not in value:
        return "****"

    protocol, rest = value.split("://", maxsplit=1)

    if ":" not in rest:
        return f"{protocol}://****@"

    username = rest.split(":", maxsplit=1)[0]

    return f"{protocol}://{username}:****@"


def mask_value(value: str) -> str:
    """
    Mascara um valor sensível, preservando apenas pequenos trechos para contexto.

    Exemplos:
    - abcdef123456 -> abcd****56
    - senha -> ****
    """
    if len(value) <= 6:
        return "****"

    if len(value) <= 12:
        return f"{value[:2]}****{value[-2:]}"

    return f"{value[:4]}****{value[-2:]}"


def _deduplicate_findings(findings: list[Finding]) -> list[Finding]:
    """
    Remove achados duplicados da mesma linha.
    """
    unique_findings: list[Finding] = []
    seen: set[tuple[Path, int, str, str]] = set()

    for finding in findings:
        key = (
            finding.file_path,
            finding.line_number,
            finding.category,
            finding.sanitized_snippet,
        )

        if key not in seen:
            seen.add(key)
            unique_findings.append(finding)

    return unique_findings