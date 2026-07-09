# Roadmap

Este documento registra melhorias planejadas e possíveis evoluções futuras do projeto `php-secret-scanner-llm`.

O artefato atual é um MVP acadêmico. Portanto, o roadmap prioriza melhorias incrementais, reprodutíveis e compatíveis com o objetivo didático do projeto.

---

## Status atual

Versão atual: `2.0.0`

Funcionalidades já implementadas:

- CLI com Typer;
- gerenciamento com uv;
- suporte a Python `>=3.13`;
- análise de arquivo PHP individual;
- análise de diretório;
- busca recursiva e não recursiva;
- heurísticas simples para detecção de segredos;
- sanitização de valores sensíveis;
- relatório Markdown;
- relatório HTML com CSS separado;
- listagem de arquivos com e sem achados;
- modos de LLM:
  - `mock`;
  - `disabled`;
  - `openai`;
- log JSONL de prompt sanitizado;
- testes manuais documentados em `docs/testes.md`.

---

## Curto prazo

Melhorias prioritárias para estabilizar o MVP.

### 1. Refinar heurísticas

- Adicionar novos padrões comuns de segredos.
- Melhorar detecção de arrays de configuração PHP.
- Melhorar detecção de headers HTTP com autenticação.
- Melhorar detecção de strings de conexão.
- Reduzir falsos positivos em variáveis carregadas por `getenv()`.

### 2. Melhorar sanitização

- Padronizar mascaramento por tipo de segredo.
- Evitar exposição excessiva de prefixos e sufixos.
- Criar testes unitários específicos para sanitização.
- Tratar strings longas e valores com caracteres especiais.

### 3. Ampliar testes

- Criar testes automatizados para `scanner.py`.
- Criar testes para `report.py`.
- Criar testes para `llm.py` em modo `mock` e `disabled`.
- Adicionar testes de regressão para valores que não devem aparecer no log.

### 4. Melhorar documentação

- Adicionar imagens do relatório HTML.
- Adicionar imagem da arquitetura em `docs/images/`.
- Documentar exemplos de falsos positivos e falsos negativos.
- Detalhar limitações da abordagem linha a linha.

---

## Médio prazo

Melhorias para tornar a ferramenta mais robusta e extensível.

### 1. Melhorar integração com LLM

- Permitir configuração de temperatura e limite de tokens.
- Adicionar timeout configurável.
- Melhorar tratamento de erros da API.
- Registrar metadados de resposta da LLM de forma segura.
- Avaliar suporte a outros provedores, como modelos locais.

### 2. Adicionar nível de confiança

- Incluir campo de confiança no relatório.
- Diferenciar achados por severidade ou prioridade.
- Separar achados confirmados por heurística de achados classificados por LLM.

### 3. Melhorar análise de contexto

- Analisar blocos próximos de código em vez de apenas uma linha.
- Considerar nome do arquivo, por exemplo `.env.php`, `config.php`, `database.php`.
- Detectar segredos em arrays associativos.
- Detectar constantes definidas com `define()`.

### 4. Melhorar relatórios

- Adicionar filtros no relatório HTML.
- Adicionar resumo por severidade.
- Adicionar data/hora da execução.
- Adicionar versão da ferramenta no relatório.
- Adicionar opção para exportar JSON.

---

## Longo prazo

Possíveis evoluções além do MVP acadêmico.

### 1. Parser PHP

- Avaliar uso de parser ou análise sintática para PHP.
- Reduzir dependência de regex.
- Identificar atribuições, constantes e arrays de forma mais precisa.

### 2. Avaliação experimental

- Criar dataset artificial com casos positivos e negativos.
- Medir falsos positivos e falsos negativos.
- Comparar execução com LLM ativada e desativada.
- Comparar diferentes modelos de LLM.
- Documentar resultados em relatório acadêmico.

### 3. Integração com pipeline

- Avaliar uso em GitHub Actions.
- Gerar relatório como artefato de pipeline.
- Definir código de saída diferente quando houver achados.
- Permitir uso em pré-commit.

### 4. Suporte a outras linguagens

- Avaliar expansão futura para JavaScript, Python ou Java.
- Isolar regras por linguagem.
- Tornar o scanner extensível por plugins.

---

## Fora do escopo atual

Por enquanto, não fazem parte do escopo principal do MVP:

- uso como ferramenta profissional de auditoria;
- garantia de detecção completa de segredos;
- substituição de ferramentas especializadas;
- análise semântica profunda de todo o projeto PHP;
- integração obrigatória com serviços externos;
- envio de valores sensíveis completos para APIs de LLM.

---

## Prioridade recomendada

Ordem sugerida para próximas evoluções:

```text
1. Testes automatizados
2. Refinamento das heurísticas
3. Melhoria da sanitização
4. Inclusão da arquitetura no README
5. Melhorias no relatório HTML
6. Avaliação experimental com dataset artificial
7. Suporte a novos provedores ou modelos locais
```

---

## Observação

Este roadmap pode ser ajustado conforme os objetivos da disciplina, o tempo disponível e os critérios de avaliação do artefato.
