# PHP Secret Scanner LLM

Ferramenta CLI, desenvolvida em Python, para identificar possíveis segredos expostos em arquivos PHP com apoio opcional de Modelos de Linguagem de Grande Escala (LLMs).

O projeto tem finalidade acadêmica e combina:

- análise estática simples;
- heurísticas baseadas em padrões comuns de segredos;
- sanitização de valores sensíveis;
- geração de relatórios em Markdown e HTML;
- uso opcional de LLM para apoio na classificação dos achados.

Todos os exemplos presentes neste repositório utilizam valores **fictícios** e não representam segredos reais.

---

## Desenvolvimento assistido por IA

O desenvolvimento deste artefato de software foi realizado com uso assistido por Inteligência Artificial, especialmente para apoio na definição da arquitetura, organização do projeto, geração de código, revisão de implementação, documentação e elaboração de exemplos.

As decisões técnicas, validações, ajustes e interpretação dos resultados permanecem sob responsabilidade do autor do projeto. O uso de IA neste contexto tem caráter auxiliar, não substituindo a análise crítica, os testes e a validação manual da ferramenta.

---

## Objetivo

O objetivo da ferramenta é analisar arquivos de código-fonte PHP e identificar possíveis segredos expostos diretamente no código, tais como:

- senhas;
- tokens;
- chaves de API;
- credenciais de banco de dados;
- secrets de serviços externos;
- chaves privadas;
- strings de conexão com credenciais;
- valores sensíveis hardcoded.

A saída da ferramenta pode ser gerada em:

- Markdown (`.md`);
- HTML (`.html`).

---

## Abordagem adotada

A ferramenta utiliza uma abordagem híbrida:

```text
Arquivos PHP
↓
Coleta de arquivos
↓
Análise linha a linha
↓
Heurísticas simples
↓
Sanitização dos trechos suspeitos
↓
Classificação com LLM simulada ou real opcional
↓
Geração de relatório Markdown ou HTML
```

A LLM não é usada como mecanismo único de detecção. Primeiro, a ferramenta identifica linhas candidatas por heurísticas. Depois, quando configurado, a LLM pode atuar como apoio semântico na classificação dos achados.

Por segurança, os trechos enviados ou preparados para envio à LLM são **sanitizados**, evitando expor o valor completo do possível segredo.

---

## Arquitetura da ferramenta

A ferramenta foi organizada em uma arquitetura simples e modular, adequada para um MVP acadêmico, mas preparada para evolução futura.

O fluxo principal inicia na interface de linha de comando, responsável por receber o caminho de entrada, as opções de execução e o formato do relatório. Em seguida, o scanner coleta os arquivos PHP, aplica heurísticas para identificar linhas candidatas e realiza a sanitização dos valores sensíveis antes da geração dos relatórios ou de eventual uso de LLM.

A integração com LLM é opcional e centralizada no módulo `llm.py`, permitindo três modos de execução: `mock`, `disabled` e `openai`. Quando o uso de LLM real é configurado, a ferramenta registra o prompt sanitizado em um log JSONL, permitindo auditar se valores sensíveis completos foram evitados antes de eventual envio à API.

![Arquitetura da solução](docs/images/arquitetura.png)

## Tecnologias utilizadas

- Python `>=3.13`
- uv
- Typer
- Rich
- python-dotenv
- Pytest
- Ruff
- OpenAI SDK, opcional para integração real com LLM

---

## Estrutura do projeto

```text
php-secret-scanner-llm/
├── .env.example
├── .gitignore
├── .python-version
├── README.md
├── CONTRIBUTING.md
├── ROADMAP.md
├── pyproject.toml
├── uv.lock
│
├── docs/
│   └── testes.md
│
├── examples/
│   ├── safe_example.php
│   ├── vulnerable_example.php
│   └── nested/
│       └── config_example.php
│
├── logs/
│   └── llm_prompts.jsonl
│
├── reports/
│   ├── relatorio.html
│   └── relatorio.md
│
├── src/
│   └── php_secret_scanner_llm/
│       ├── __init__.py
│       ├── cli.py
│       ├── scanner.py
│       ├── llm.py
│       ├── report.py
│       └── assets/
│           ├── __init__.py
│           └── report.css
│
└── tests/
    └── test_scanner.py
```

Observação: os diretórios `reports/` e `logs/` podem ser criados automaticamente durante a execução da ferramenta.

---

## Principais arquivos

| Arquivo | Responsabilidade |
|---|---|
| `cli.py` | Define a interface de linha de comando com Typer. |
| `scanner.py` | Coleta arquivos PHP, aplica heurísticas, identifica achados e sanitiza trechos. |
| `llm.py` | Centraliza a integração com LLM, incluindo modos `mock`, `disabled` e `openai`. |
| `report.py` | Gera relatórios Markdown e HTML. |
| `assets/report.css` | Define o estilo visual do relatório HTML. |
| `examples/` | Contém arquivos PHP fictícios para testes manuais. |
| `teste.md` | Documenta os testes de reprodutibilidade do artefato. |

---

## Instalação do ambiente Python e uv

Esta seção descreve como preparar o ambiente necessário para executar o artefato.

O projeto foi desenvolvido considerando:

- Python `>=3.13`;
- gerenciador de projetos e dependências `uv`;
- execução da CLI por meio de `uv run`.

### 1. Verificar se o Python está instalado

No terminal, execute:

```powershell
python --version
```

ou:

```powershell
py --version
```

O projeto requer Python `>=3.13`.

Caso o Python não esteja instalado, ele pode ser obtido pelo site oficial:

```text
https://www.python.org/downloads/
```

No Windows, durante a instalação, é recomendável marcar a opção para adicionar o Python ao `PATH`, quando disponível.

### 2. Instalar o uv

No Windows PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

No macOS ou Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Após a instalação, confirme a versão:

```powershell
uv --version
```

### 3. Instalar Python com uv, se necessário

Também é possível instalar uma versão específica do Python usando o próprio `uv`:

```powershell
uv python install 3.13
```

Para listar versões instaladas ou disponíveis:

```powershell
uv python list
```

### 4. Clonar o repositório

```powershell
git clone <URL_DO_REPOSITORIO>
cd php-secret-scanner-llm
```

### 5. Sincronizar dependências do projeto

```powershell
uv sync
```

Esse comando cria ou atualiza o ambiente virtual local e instala as dependências definidas no `pyproject.toml` e no `uv.lock`.

### 6. Validar a instalação

Execute:

```powershell
uv run php-secret-scan --help
```

Resultado esperado: a CLI deve exibir a ajuda da ferramenta, incluindo opções como `--output`, `--llm-provider`, `--llm-model`, `--recursive`, `--no-recursive`, `--verbose` e `--llm-prompt-log`.

### 7. Executar um teste rápido

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider mock --verbose
```

Se o comando finalizar com sucesso, o relatório HTML será gerado em:

```text
reports/relatorio.html
```

---

## Instalação e preparação

Clone o repositório:

```powershell
git clone <URL_DO_REPOSITORIO>
cd php-secret-scanner-llm
```

Instale/sincronize as dependências com o `uv`:

```powershell
uv sync
```

Verifique se a CLI está funcionando:

```powershell
uv run php-secret-scan --help
```

---

## Configuração do projeto

O projeto utiliza o seguinte comando CLI configurado no `pyproject.toml`:

```toml
[project.scripts]
php-secret-scan = "php_secret_scanner_llm.cli:app"
```

Isso permite executar a ferramenta com:

```powershell
uv run php-secret-scan
```

---

## Configuração da LLM

A ferramenta suporta três modos principais:

| Provider | Descrição |
|---|---|
| `mock` | Modo padrão. Simula a LLM sem chamar API externa. |
| `disabled` | Desativa o uso de LLM e usa apenas heurísticas. |
| `openai` | Usa API real da OpenAI, se houver chave configurada. |

O arquivo `.env.example` apresenta as variáveis esperadas:

```env
# Configuração da LLM
# Este arquivo é apenas um exemplo.
# Nunca coloque chaves reais aqui.

# Opções suportadas:
# mock      -> simula a LLM
# disabled  -> usa apenas heurísticas
# openai    -> usa API real da OpenAI
LLM_PROVIDER=mock

# Para mock:
LLM_MODEL=mock-model

# Para OpenAI, exemplo:
# LLM_PROVIDER=openai
# LLM_MODEL=gpt-5.5

# Chave da API.
# Use apenas no arquivo .env local ou em variável de ambiente.
LLM_API_KEY=

# Alternativamente, o SDK da OpenAI também reconhece:
# OPENAI_API_KEY=
```

Para usar uma API real, crie um arquivo `.env` local na raiz do projeto:

```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-5.5
LLM_API_KEY=sua_chave_local
```

Atenção: o arquivo `.env` não deve ser versionado.

---

## Segurança no uso de LLM

Como a ferramenta analisa possíveis segredos, é importante evitar o envio de valores sensíveis completos para APIs externas.

Por isso, a integração com LLM foi projetada para enviar apenas:

- trecho de código sanitizado;
- nome ou contexto da variável/chave;
- caminho do arquivo;
- número da linha;
- metadados úteis para classificação.

Exemplo de trecho sanitizado:

```php
$apiKey = "sk-e****89";
```

A chave completa não deve aparecer no relatório nem no log de prompt.

---

## Uso básico

### Analisar um arquivo PHP

```powershell
uv run php-secret-scan examples/vulnerable_example.php --output reports/relatorio.html --verbose
```

### Analisar um diretório

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --verbose
```

Por padrão, a análise de diretórios é recursiva.

### Analisar diretório sem entrar em subpastas

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --no-recursive --verbose
```

### Gerar relatório Markdown

```powershell
uv run php-secret-scan examples --output reports/relatorio.md --verbose
```

### Gerar relatório HTML

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --verbose
```

---

## Opções da CLI

| Opção | Descrição |
|---|---|
| `input_path` | Arquivo PHP ou diretório contendo arquivos PHP. |
| `--output`, `-o` | Caminho do relatório de saída. Suporta `.md` e `.html`. |
| `--llm-provider` | Define o provedor de LLM: `mock`, `disabled` ou `openai`. |
| `--llm-model` | Define o modelo de LLM utilizado. |
| `--recursive` | Busca arquivos PHP recursivamente em diretórios. |
| `--no-recursive` | Analisa apenas arquivos PHP diretamente no diretório informado. |
| `--verbose`, `-v` | Exibe informações detalhadas durante a execução. |
| `--llm-prompt-log` | Gera arquivo JSONL com os prompts sanitizados preparados/enviados à LLM. |

---

## Exemplos de execução

### Modo padrão com LLM simulada

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider mock --verbose
```

### Modo sem LLM

```powershell
uv run php-secret-scan examples --output reports/relatorio_sem_llm.html --llm-provider disabled --verbose
```

### Modo OpenAI sem chave, gerando log de prompt

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai_sem_chave.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts.jsonl --verbose
```

Nesse caso, se nenhuma chave estiver configurada, a ferramenta não deve quebrar. Ela registra o prompt sanitizado preparado e marca o campo `sent_to_provider` como `false`.

### Modo OpenAI com chave real

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts_openai.jsonl --verbose
```

Para este modo, é necessário configurar `LLM_API_KEY` ou `OPENAI_API_KEY`.

---

## Relatórios gerados

A ferramenta pode gerar dois formatos de relatório.

### Relatório Markdown

O relatório Markdown contém:

- resumo geral;
- provedor e modelo de LLM utilizados;
- total de arquivos PHP analisados;
- arquivos com achados;
- arquivos sem achados;
- total de achados;
- tabelas com linha, categoria, trecho sanitizado e justificativa.

Exemplo simplificado:

```markdown
# Relatório de Segredos Expostos

## Resumo geral

- **Caminho analisado:** `examples`
- **Provedor de LLM:** `mock`
- **Modelo de LLM:** `mock-model`
- **Arquivos PHP analisados:** 3
- **Arquivos com achados:** 2
- **Arquivos sem achados:** 1
- **Total de achados:** 7
```

### Relatório HTML

O relatório HTML apresenta:

- cabeçalho visual;
- cards de resumo;
- resumo por categoria;
- seção de arquivos analisados sem achados;
- seção de arquivos analisados com achados;
- tabelas por arquivo;
- trechos sanitizados;
- justificativas da detecção.

O estilo do relatório HTML é definido no arquivo:

```text
src/php_secret_scanner_llm/assets/report.css
```

---

## Log de prompts da LLM

A opção `--llm-prompt-log` gera um arquivo JSONL com os prompts sanitizados preparados ou enviados à LLM.

Exemplo:

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts.jsonl --verbose
```

Exemplo de entrada no log:

```json
{
  "timestamp_utc": "2026-07-05T00:00:00+00:00",
  "provider": "openai",
  "model": "gpt-5.5",
  "file_path": "examples/vulnerable_example.php",
  "line_number": 7,
  "sent_to_provider": false,
  "sanitized_code_line": "$apiKey = \"sk-e****89\";",
  "system_instructions": "...",
  "user_prompt": "..."
}
```

O log serve para auditar se o prompt foi sanitizado antes de eventual envio à API.

O log não deve conter:

- chave da API;
- segredo completo;
- senha completa;
- token completo;
- chave de API completa.

---

## Categorias de achados

A ferramenta pode classificar achados em categorias como:

- `Senha/Credencial`;
- `Token`;
- `Chave de API`;
- `Secret`;
- `Chave privada`;
- `String de conexão com credencial`;
- `Valor sensível hardcoded`;
- `Indefinido`.

---

## Exemplos de código detectável

Exemplos fictícios:

```php
$dbPassword = "senha_ficticia_123";
$apiKey = "sk-exemplo-ficticio-123456789";
$token = "token_ficticio_abcdef123456";
$clientSecret = "secret_ficticio_123456";
$connection = "mysql://usuario:senha_ficticia@localhost:3306/app";
```

No relatório, os valores devem aparecer mascarados, por exemplo:

```php
$apiKey = "sk-e****89";
```

---

## Tratamento de erros

A CLI realiza validações básicas, incluindo:

| Situação | Comportamento esperado |
|---|---|
| Caminho de entrada inexistente | Exibe erro e encerra. |
| Arquivo de entrada sem extensão `.php` | Exibe erro e encerra. |
| Diretório sem arquivos `.php` | Exibe erro e encerra. |
| Caminho de saída apontando para diretório | Exibe erro e encerra. |
| Saída com extensão diferente de `.md` ou `.html` | Exibe erro e encerra. |
| Provedor de LLM inválido | Exibe erro e encerra. |
| Provedor OpenAI sem chave | Exibe aviso e continua com fallback local. |

---

## Testes de reprodutibilidade

Os testes manuais do artefato estão documentados no arquivo:

```text
teste.md
```

Esse arquivo descreve:

- preparação dos arquivos PHP de exemplo;
- geração de relatório HTML;
- geração de relatório Markdown;
- execução sem LLM;
- execução com OpenAI sem chave;
- validação do log de prompt sanitizado;
- validação de busca recursiva e não recursiva;
- validação de formato inválido;
- checklist final.

Para executar o cenário principal de demonstração:

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider mock --verbose
```

Para gerar log de prompt sanitizado:

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai_sem_chave.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts.jsonl --verbose
```

---

## Desenvolvimento

### Executar testes automatizados

```powershell
uv run pytest
```

### Executar linter

```powershell
uv run ruff check
```

### Formatar código com Ruff

```powershell
uv run ruff format
```

---

## Limitações conhecidas

Esta ferramenta é um MVP acadêmico e possui limitações:

- pode gerar falsos positivos;
- pode gerar falsos negativos;
- não realiza parsing completo da linguagem PHP;
- analisa principalmente linha a linha;
- a detecção depende de heurísticas simples;
- a integração real com LLM depende de chave de API;
- a classificação da LLM pode variar conforme o modelo utilizado;
- segredos muito ofuscados ou montados dinamicamente podem não ser detectados.

---

## Boas práticas de segurança

- Nunca versionar arquivos `.env`.
- Nunca inserir chaves reais no código-fonte.
- Nunca usar segredos reais nos exemplos.
- Revisar o arquivo de log antes de compartilhá-lo.
- Usar o modo `mock` ou `disabled` quando não for necessário chamar API externa.
- Garantir que os valores enviados à LLM estejam sanitizados.
- Tratar os relatórios gerados como artefatos potencialmente sensíveis.

---

## Status do projeto

Versão atual: `2.0.0`

Funcionalidades implementadas:

- CLI com Typer;
- gerenciamento com uv;
- análise de arquivo PHP individual;
- análise de diretório;
- busca recursiva e não recursiva;
- heurísticas simples para detecção de segredos;
- sanitização de valores sensíveis;
- relatório Markdown;
- relatório HTML com CSS separado;
- listagem de arquivos com e sem achados;
- modo LLM `mock`;
- modo LLM `disabled`;
- modo LLM `openai` opcional;
- log de prompt sanitizado;
- testes manuais documentados em `teste.md`.

---

## Aviso

Esta ferramenta é um artefato experimental, desenvolvido exclusivamente para fins acadêmicos no contexto de uma disciplina de curso de mestrado.

O projeto não foi concebido, validado ou homologado para uso real em ambientes de produção, auditorias profissionais de segurança, processos corporativos ou qualquer situação que exija garantia de precisão, completude ou confiabilidade.

A ferramenta pode apresentar falsos positivos, falsos negativos, limitações técnicas e comportamentos inesperados. Portanto, não deve ser utilizada como única fonte de análise para identificação de segredos expostos ou vulnerabilidades em código-fonte.

O autor não se responsabiliza por quaisquer danos, perdas, falhas, decisões, incidentes de segurança, exposições indevidas, interpretações equivocadas ou quaisquer outras situações decorrentes do uso, modificação, distribuição ou execução desta ferramenta.

O uso deste artefato é de inteira responsabilidade de quem o utiliza.

---

## Licença

Todos os direitos são reservados ao autor.

Não é permitido o uso comercial deste software, de seu código-fonte, documentação, relatórios, exemplos ou quaisquer partes do projeto sem autorização prévia e expressa do autor.

O uso deste artefato somente é permitido para fins acadêmicos, educacionais ou de estudo, desde que preservados os créditos de autoria e esta declaração de licença.

---

## Documentação complementar

Além deste `README.md`, o repositório possui documentos auxiliares:

| Documento | Finalidade |
|---|---|
| `docs/testes.md` | Descreve os testes manuais de reprodutibilidade do artefato. |
| `CONTRIBUTING.md` | Apresenta orientações para contribuição, padronização, testes e cuidados de segurança. |
| `ROADMAP.md` | Lista melhorias planejadas, ideias futuras e possíveis evoluções da ferramenta. |

