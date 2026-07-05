"""
Módulo responsável pela integração com LLM.

"""

from __future__ import annotations

import json
import os
from typing import Any
from datetime import UTC, datetime
from pathlib import Path


SUPPORTED_LLM_PROVIDERS = {"mock", "disabled", "openai"}


def classify_with_llm(
    code_line: str,
    provider: str = "mock",
    model: str = "mock-model",
    variable_context: str = "",
    file_path: str = "",
    line_number: int | None = None,
    prompt_log_path: Path | None = None,
) -> dict[str, str | bool | float]:
    """
    Classifica uma linha suspeita com apoio de LLM.

    Importante:
    - A linha recebida por esta função deve estar sanitizada.
    - O valor sensível completo não deve ser enviado para APIs externas.
    """
    normalized_provider = provider.lower().strip()

    if normalized_provider == "disabled":
        return {
            "is_secret": False,
            "category": "Indefinido",
            "justification": "Uso de LLM desativado. Classificação baseada apenas em heurísticas.",
            "confidence": 0.0,
        }

    if normalized_provider == "mock":
        return classify_with_mock_llm(code_line)

    if normalized_provider == "openai":
        return classify_with_openai(
            code_line=code_line,
            model=model,
            variable_context=variable_context,
            file_path=file_path,
            line_number=line_number,
            prompt_log_path=prompt_log_path,
        )

    return {
        "is_secret": False,
        "category": "Indefinido",
        "justification": f"Provedor de LLM não suportado: {provider}",
        "confidence": 0.0,
    }


def classify_with_mock_llm(code_line: str) -> dict[str, str | bool | float]:
    """
    Simula uma classificação feita por LLM.

    Este modo não chama API externa e é adequado para testes acadêmicos.
    """
    normalized_line = code_line.lower()

    if "private key" in normalized_line:
        return {
            "is_secret": True,
            "category": "Chave privada",
            "justification": (
                "A linha contém marcador típico de chave privada. "
                "Classificação realizada em modo LLM simulado."
            ),
            "confidence": 0.95,
        }

    if any(term in normalized_line for term in ["apikey", "api_key", "api key"]):
        return {
            "is_secret": True,
            "category": "Chave de API",
            "justification": (
                "A linha contém referência a uma possível chave de API hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
            "confidence": 0.90,
        }

    if "token" in normalized_line:
        return {
            "is_secret": True,
            "category": "Token",
            "justification": (
                "A linha contém referência a um possível token hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
            "confidence": 0.90,
        }

    if any(term in normalized_line for term in ["password", "passwd", "senha", "pwd"]):
        return {
            "is_secret": True,
            "category": "Senha/Credencial",
            "justification": (
                "A linha contém referência a uma possível senha ou credencial "
                "definida diretamente no código. Classificação realizada em modo LLM simulado."
            ),
            "confidence": 0.90,
        }

    if "secret" in normalized_line:
        return {
            "is_secret": True,
            "category": "Secret",
            "justification": (
                "A linha contém referência a um possível secret hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
            "confidence": 0.85,
        }

    return {
        "is_secret": False,
        "category": "Indefinido",
        "justification": "Nenhum indício semântico forte foi identificado no modo simulado.",
        "confidence": 0.0,
    }


def classify_with_openai(
    code_line: str,
    model: str,
    variable_context: str = "",
    file_path: str = "",
    line_number: int | None = None,
    prompt_log_path: Path | None = None,
) -> dict[str, str | bool | float]:
    """
    Classifica uma linha suspeita usando a API da OpenAI.

    A entrada enviada à API deve estar sanitizada.
    """
    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")

    system_instructions = build_system_instructions()
    user_prompt = build_user_prompt(
        code_line=code_line,
        variable_context=variable_context,
        file_path=file_path,
        line_number=line_number,
    )

    write_prompt_log(
        prompt_log_path=prompt_log_path,
        provider="openai",
        model=model,
        file_path=file_path,
        line_number=line_number,
        sanitized_code_line=code_line,
        system_instructions=system_instructions,
        user_prompt=user_prompt,
        sent_to_provider=False,
    )

    if not api_key:
        return {
            "is_secret": False,
            "category": "Indefinido",
            "justification": (
                "Provedor OpenAI selecionado, mas nenhuma chave foi encontrada em "
                "LLM_API_KEY ou OPENAI_API_KEY. A classificação por LLM foi ignorada."
            ),
            "confidence": 0.0,
        }

    try:
        from openai import OpenAI
    except ImportError:
        return {
            "is_secret": False,
            "category": "Indefinido",
            "justification": (
                "Pacote openai não instalado. Execute: uv add openai"
            ),
            "confidence": 0.0,
        }

    try:
        client = OpenAI(api_key=api_key)

        system_instructions = build_system_instructions()
        user_prompt = build_user_prompt(
            code_line=code_line,
            variable_context=variable_context,
            file_path=file_path,
            line_number=line_number,
        )

        write_prompt_log(
            prompt_log_path=prompt_log_path,
            provider="openai",
            model=model,
            file_path=file_path,
            line_number=line_number,
            sanitized_code_line=code_line,
            system_instructions=system_instructions,
            user_prompt=user_prompt,
            sent_to_provider=True,
        )

        response = client.responses.create(
            model=model,
            instructions=system_instructions,
            input=user_prompt,
        )

        return parse_llm_response(response.output_text)

    except Exception as exc:
        return {
            "is_secret": False,
            "category": "Indefinido",
            "justification": (
                "Falha ao consultar a API da OpenAI. "
                f"A classificação por LLM foi ignorada. Erro: {type(exc).__name__}"
            ),
            "confidence": 0.0,
        }


def build_system_instructions() -> str:
    """
    Define as instruções da LLM.
    """
    return """
Você é um analisador de segurança de aplicações.

Sua tarefa é avaliar uma linha de código PHP previamente sanitizada e indicar
se ela aparenta conter um segredo exposto diretamente no código.

Regras:
- Não invente valores sensíveis.
- Não tente reconstruir valores mascarados.
- Considere apenas o trecho sanitizado e os metadados recebidos.
- Responda somente em JSON válido.
- Não inclua Markdown.
- Não inclua comentários fora do JSON.

Formato obrigatório:
{
  "is_secret": true ou false,
  "category": "Senha/Credencial | Token | Chave de API | Secret | Chave privada | String de conexão com credencial | Valor sensível hardcoded | Indefinido",
  "justification": "breve justificativa em português",
  "confidence": número entre 0 e 1
}
""".strip()


def build_user_prompt(
    code_line: str,
    variable_context: str = "",
    file_path: str = "",
    line_number: int | None = None,
) -> str:
    """
    Monta o prompt enviado para a LLM.

    O trecho de código já deve chegar sanitizado.
    """
    return f"""
Analise a possível exposição de segredo no código PHP abaixo.

Arquivo: {file_path or "não informado"}
Linha: {line_number or "não informada"}
Contexto da variável/chave: {variable_context or "não informado"}

Trecho sanitizado:
{code_line}

Retorne apenas JSON válido.
""".strip()


def parse_llm_response(text: str) -> dict[str, str | bool | float]:
    """
    Interpreta a resposta textual da LLM como JSON.
    """
    data = extract_json_object(text)

    is_secret = bool(data.get("is_secret", False))
    category = normalize_category(str(data.get("category", "Indefinido")))
    justification = str(data.get("justification", "")).strip()
    confidence = normalize_confidence(data.get("confidence", 0.0))

    if not justification:
        justification = "Classificação realizada por LLM sem justificativa detalhada."

    return {
        "is_secret": is_secret,
        "category": category,
        "justification": justification[:500],
        "confidence": confidence,
    }


def extract_json_object(text: str) -> dict[str, Any]:
    """
    Extrai um objeto JSON de uma resposta textual.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")

        if start == -1 or end == -1 or end <= start:
            return {}

        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return {}


def normalize_category(category: str) -> str:
    """
    Normaliza categorias retornadas pela LLM.
    """
    allowed_categories = {
        "Senha/Credencial",
        "Token",
        "Chave de API",
        "Secret",
        "Chave privada",
        "String de conexão com credencial",
        "Valor sensível hardcoded",
        "Indefinido",
    }

    if category in allowed_categories:
        return category

    normalized = category.lower()

    if "senha" in normalized or "password" in normalized or "credencial" in normalized:
        return "Senha/Credencial"

    if "token" in normalized:
        return "Token"

    if "api" in normalized:
        return "Chave de API"

    if "secret" in normalized:
        return "Secret"

    if "privada" in normalized or "private key" in normalized:
        return "Chave privada"

    if "conex" in normalized or "connection" in normalized:
        return "String de conexão com credencial"

    return "Indefinido"


def normalize_confidence(value: Any) -> float:
    """
    Normaliza o nível de confiança para o intervalo 0.0 a 1.0.
    """
    try:
        confidence = float(value)
    except (TypeError, ValueError):
        return 0.0

    return max(0.0, min(confidence, 1.0))

def write_prompt_log(
    prompt_log_path: Path | None,
    provider: str,
    model: str,
    file_path: str,
    line_number: int | None,
    sanitized_code_line: str,
    system_instructions: str,
    user_prompt: str,
    sent_to_provider: bool,
) -> None:
    """
    Registra em JSONL o prompt sanitizado preparado/enviado à LLM.

    O log não deve conter chave de API nem valor sensível bruto.
    """
    if prompt_log_path is None:
        return

    prompt_log_path.parent.mkdir(parents=True, exist_ok=True)

    entry = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "provider": provider,
        "model": model,
        "file_path": file_path,
        "line_number": line_number,
        "sent_to_provider": sent_to_provider,
        "sanitized_code_line": sanitized_code_line,
        "system_instructions": system_instructions,
        "user_prompt": user_prompt,
    }

    with prompt_log_path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")