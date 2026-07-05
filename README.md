# PHP Secret Scanner

Ferramenta CLI, desenvolvida em Python, para identificar possíveis segredos expostos em arquivos PHP.

Este projeto tem finalidade acadêmica e busca combinar heurísticas simples, análise estática e apoio de Modelos de Linguagem de Grande Escala (LLMs) para detectar indícios de:

* senhas hardcoded;
* tokens;
* chaves de API;
* credenciais de banco de dados;
* secrets de serviços externos;
* chaves privadas;
* valores sensíveis expostos diretamente no código.

## Desenvolvimento assistido por IA

O desenvolvimento deste artefato de software é realizado com uso assistido por Inteligência Artificial, especialmente para apoio na definição da arquitetura, organização do projeto, geração de código, revisão de implementação, documentação e elaboração de exemplos.

As decisões técnicas, validações, ajustes e interpretação dos resultados permanecem sob responsabilidade do autor do projeto. O uso de IA neste contexto tem caráter auxiliar, não substituindo a análise crítica e a validação manual da ferramenta.

## Tecnologias

* Python
* uv
* Typer
* Rich
* Pytest
* LLM em modo simulado no MVP

## Execução prevista

```bash
uv run php-secret-scan examples/vulnerable_example.php --output reports/relatorio.md
```

## Configuração de LLM

No MVP, a ferramenta poderá usar o modo simulado:

```env
LLM_PROVIDER=mock
LLM_MODEL=mock-model
LLM_API_KEY=
```

No futuro, uma API real poderá ser configurada por variáveis de ambiente.

Nunca inclua chaves reais no código-fonte ou em arquivos versionados.

## Aviso

Os arquivos em `examples/` usam valores fictícios apenas para fins de teste.
