"""
Módulo responsável pela integração com LLM.

No MVP, funcionará em modo simulado.
Futuramente, poderá chamar uma API real usando variáveis de ambiente.
"""

from __future__ import annotations


def classify_with_llm(
    code_line: str,
    provider: str = "mock",
    model: str = "mock-model",
) -> dict[str, str | bool]:
    """
    Simula uma classificação feita por LLM.

    No MVP, esta função não chama uma API externa.
    Futuramente, este ponto poderá ser substituído por uma chamada real
    usando variáveis de ambiente, como LLM_API_KEY.
    """
    normalized_line = code_line.lower()

    if "private key" in normalized_line:
        return {
            "is_secret": True,
            "category": "Chave privada",
            "justification": (
                "A linha contém um marcador típico de chave privada. "
                "Classificação realizada em modo LLM simulado."
            ),
        }

    if any(term in normalized_line for term in ["apikey", "api_key", "api key"]):
        return {
            "is_secret": True,
            "category": "Chave de API",
            "justification": (
                "A linha contém referência a uma possível chave de API hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
        }

    if "token" in normalized_line:
        return {
            "is_secret": True,
            "category": "Token",
            "justification": (
                "A linha contém referência a um possível token hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
        }

    if any(term in normalized_line for term in ["password", "passwd", "senha", "pwd"]):
        return {
            "is_secret": True,
            "category": "Senha/Credencial",
            "justification": (
                "A linha contém referência a uma possível senha ou credencial "
                "definida diretamente no código. Classificação realizada em modo LLM simulado."
            ),
        }

    if "secret" in normalized_line:
        return {
            "is_secret": True,
            "category": "Secret",
            "justification": (
                "A linha contém referência a um possível secret hardcoded. "
                "Classificação realizada em modo LLM simulado."
            ),
        }

    return {
        "is_secret": False,
        "category": "Indefinido",
        "justification": (
            f"Nenhum indício semântico forte foi identificado pelo provedor {provider} "
            f"com o modelo {model} em modo simulado."
        ),
    }