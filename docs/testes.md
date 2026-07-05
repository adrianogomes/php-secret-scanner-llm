# Testes de Reprodutibilidade — PHP Secret Scanner LLM

Este documento descreve os testes manuais de reprodutibilidade do artefato `php-secret-scanner-llm`.

O objetivo é permitir que outra pessoa consiga reproduzir a execução da ferramenta, validar os relatórios gerados e verificar se os valores sensíveis são mascarados corretamente.

Todos os valores usados nos exemplos são **fictícios** e servem apenas para fins acadêmicos.

---

## 1. Pré-requisitos

Antes de executar os testes, verifique se:

- o projeto foi clonado localmente;
- o `uv` está instalado;
- o projeto usa Python `>=3.13`;
- as dependências foram instaladas ou sincronizadas pelo `uv`;
- os comandos estão sendo executados na raiz do repositório.

Para verificar se a CLI está disponível, execute:

```powershell
uv run php-secret-scan --help
```

Resultado esperado: a ajuda da ferramenta deve ser exibida, incluindo opções como:

- `--output`;
- `--llm-provider`;
- `--llm-model`;
- `--recursive`;
- `--no-recursive`;
- `--verbose`;
- `--llm-prompt-log`.

---

## 2. Estrutura esperada dos arquivos de teste

A estrutura usada nos testes será:

```text
examples/
├── safe_example.php
├── vulnerable_example.php
└── nested/
    └── config_example.php

reports/
├── relatorio.html
├── relatorio.md
├── relatorio_sem_llm.html
├── relatorio_openai_sem_chave.html
└── relatorio_nao_recursivo.html

logs/
└── llm_prompts.jsonl
```

Os diretórios `reports/` e `logs/` podem ser criados automaticamente durante a execução da ferramenta.

---

## 3. Preparação dos arquivos PHP de exemplo

### 3.1. Arquivo seguro

Crie ou substitua o arquivo:

```text
examples/safe_example.php
```

com o conteúdo abaixo:

```php
<?php

// Exemplo seguro.
// As credenciais são carregadas por variáveis de ambiente.

$dbUser = getenv("DB_USER");
$dbPassword = getenv("DB_PASSWORD");
$apiKey = getenv("API_KEY");

echo "Configuração carregada por variáveis de ambiente.";
```

Esse arquivo deve ser analisado, mas **não deve gerar achados**, pois não contém valores sensíveis hardcoded.

---

### 3.2. Arquivo vulnerável principal

Crie ou substitua o arquivo:

```text
examples/vulnerable_example.php
```

com o conteúdo abaixo:

```php
<?php

// Exemplo artificial para fins acadêmicos.
// Os valores abaixo são fictícios e não representam segredos reais.

$dbPassword = "senha_ficticia_123";
$apiKey = "sk-exemplo-ficticio-123456789";
$token = "token_ficticio_abcdef123456";
$clientSecret = "secret_ficticio_123456";
```

Esse arquivo deve gerar achados para:

- senha/credencial;
- chave de API;
- token;
- secret.

---

### 3.3. Arquivo vulnerável em subdiretório

Crie o diretório:

```powershell
mkdir examples\nested
```

Crie ou substitua o arquivo:

```text
examples/nested/config_example.php
```

com o conteúdo abaixo:

```php
<?php

// Exemplo artificial para validar busca recursiva.

$databasePassword = "db_pass_ficticio_987654";
$authToken = "auth_token_ficticio_abcdef";
$connection = "mysql://usuario:senha_ficticia@localhost:3306/app";
```

Esse arquivo deve gerar achados para:

- senha/credencial;
- token;
- string de conexão com credencial.

---

## 4. Teste 1 — Gerar relatório HTML com LLM em modo mock

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --verbose
```

Resultado esperado no terminal:

```text
Relatório gerado com sucesso: reports\relatorio.html
```

Também deve aparecer uma mensagem indicando que possíveis segredos foram encontrados.

Abra o relatório HTML:

```powershell
start reports/relatorio.html
```

O relatório deve apresentar, aproximadamente:

```text
Provedor de LLM: mock
Modelo de LLM: mock-model
Arquivos PHP analisados: 3
Arquivos com achados: 2
Arquivos sem achados: 1
```

A seção **Arquivos analisados sem achados** deve listar:

```text
examples/safe_example.php
```

A seção **Arquivos analisados com achados** deve listar:

```text
examples/vulnerable_example.php
examples/nested/config_example.php
```

Critérios de validação:

- o relatório HTML foi criado;
- o layout foi carregado corretamente;
- o arquivo seguro aparece na seção de arquivos sem achados;
- os arquivos vulneráveis aparecem na seção de arquivos com achados;
- os valores sensíveis aparecem mascarados.

---

## 5. Teste 2 — Gerar relatório Markdown

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio.md --verbose
```

Visualize o relatório:

```powershell
Get-Content reports/relatorio.md
```

O relatório Markdown deve conter uma estrutura semelhante a:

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

## Arquivos analisados sem achados

- `examples/safe_example.php`

## Arquivos analisados com achados
```

Critérios de validação:

- o relatório Markdown foi criado;
- o resumo geral mostra o provedor e o modelo de LLM;
- o arquivo seguro aparece como analisado sem achados;
- os arquivos vulneráveis aparecem com tabelas de achados;
- os valores aparecem mascarados.

---

## 6. Teste 3 — Executar sem uso de LLM

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio_sem_llm.html --llm-provider disabled --verbose
```

Resultado esperado no terminal:

```text
Aviso: uso de LLM desativado. A análise usará apenas heurísticas.
Relatório gerado com sucesso: reports\relatorio_sem_llm.html
```

Abra o relatório:

```powershell
start reports/relatorio_sem_llm.html
```

O relatório deve indicar:

```text
Provedor de LLM: disabled
```

Critérios de validação:

- a ferramenta executa sem LLM;
- os achados continuam sendo identificados por heurísticas;
- o relatório informa que o provedor utilizado foi `disabled`.

---

## 7. Teste 4 — Gerar log de prompt sanitizado com OpenAI sem chave

Este teste verifica se o prompt preparado para a LLM está sanitizado.

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai_sem_chave.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts.jsonl --verbose
```

Resultado esperado no terminal:

```text
Aviso: provedor OpenAI selecionado, mas nenhuma chave foi encontrada em LLM_API_KEY ou OPENAI_API_KEY.
Relatório gerado com sucesso: reports\relatorio_openai_sem_chave.html
Log de prompts da LLM: logs\llm_prompts.jsonl
```

Visualize o log:

```powershell
Get-Content logs/llm_prompts.jsonl
```

O arquivo deve conter entradas em formato JSONL, uma por linha, com campos semelhantes a:

```json
{
  "provider": "openai",
  "model": "gpt-5.5",
  "sent_to_provider": false,
  "sanitized_code_line": "$apiKey = \"sk-e****89\";",
  "user_prompt": "..."
}
```

Critérios de validação:

- o arquivo `logs/llm_prompts.jsonl` foi criado;
- o log contém o provedor e o modelo;
- o log contém o prompt preparado;
- o campo `sanitized_code_line` contém valores mascarados;
- o campo `sent_to_provider` fica como `false` quando não há chave.

---

## 8. Teste 5 — Validar que valores sensíveis não aparecem no log

Execute os comandos abaixo:

```powershell
Select-String -Path logs/llm_prompts.jsonl -Pattern "sk-exemplo-ficticio-123456789"
Select-String -Path logs/llm_prompts.jsonl -Pattern "senha_ficticia_123"
Select-String -Path logs/llm_prompts.jsonl -Pattern "token_ficticio_abcdef123456"
Select-String -Path logs/llm_prompts.jsonl -Pattern "secret_ficticio_123456"
```

Resultado esperado: **nenhum comando deve retornar resultado**.

Isso indica que os valores completos não foram gravados no log.

---

## 9. Teste 6 — Validar busca não recursiva

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio_nao_recursivo.html --no-recursive --verbose
```

Abra o relatório:

```powershell
start reports/relatorio_nao_recursivo.html
```

Resultado esperado:

- o arquivo `examples/safe_example.php` deve ser analisado;
- o arquivo `examples/vulnerable_example.php` deve ser analisado;
- o arquivo `examples/nested/config_example.php` **não deve ser analisado**.

No relatório, o total esperado é:

```text
Arquivos PHP analisados: 2
```

---

## 10. Teste 7 — Validar rejeição de formato inválido

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio.txt
```

Resultado esperado:

```text
O relatório de saída deve ter extensão .md ou .html
```

---

## 11. Teste 8 — Validar arquivo PHP individual

Execute:

```powershell
uv run php-secret-scan examples/vulnerable_example.php --output reports/relatorio_arquivo_individual.html --verbose
```

Abra o relatório:

```powershell
start reports/relatorio_arquivo_individual.html
```

Resultado esperado:

```text
Arquivos PHP analisados: 1
Arquivos com achados: 1
Arquivos sem achados: 0
```

---

## 12. Teste opcional — Execução com OpenAI real

Este teste só deve ser executado se houver uma chave real de API configurada localmente.

Crie um arquivo `.env` na raiz do projeto:

```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-5.5
LLM_API_KEY=sua_chave_local
```

Atenção:

- não versionar o arquivo `.env`;
- não inserir chave real no código-fonte;
- não inserir chave real no `.env.example`;
- garantir que `.env` está no `.gitignore`.

Execute:

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai_real.html --llm-prompt-log logs/llm_prompts_openai_real.jsonl --verbose
```

Resultado esperado:

- o relatório HTML deve ser gerado;
- o relatório deve indicar `Provedor de LLM: openai`;
- o relatório deve indicar o modelo configurado;
- o log deve ser gerado;
- o campo `sent_to_provider` deve aparecer como `true`.

---

## 13. Checklist final de validação

```text
[ ] A CLI exibe ajuda com `uv run php-secret-scan --help`.
[ ] A ferramenta analisa um arquivo PHP individual.
[ ] A ferramenta analisa um diretório com múltiplos arquivos PHP.
[ ] A ferramenta analisa subdiretórios com `--recursive`.
[ ] A ferramenta ignora subdiretórios com `--no-recursive`.
[ ] A ferramenta gera relatório HTML.
[ ] A ferramenta gera relatório Markdown.
[ ] O relatório mostra o provedor de LLM utilizado.
[ ] O relatório mostra o modelo de LLM utilizado.
[ ] O relatório mostra arquivos analisados sem achados.
[ ] O relatório mostra arquivos analisados com achados.
[ ] Os valores sensíveis são mascarados no relatório.
[ ] A ferramenta funciona com `--llm-provider mock`.
[ ] A ferramenta funciona com `--llm-provider disabled`.
[ ] A ferramenta lida com `--llm-provider openai` sem chave, sem quebrar.
[ ] A ferramenta gera log de prompt sanitizado.
[ ] O log não contém chave de API.
[ ] O log não contém valores sensíveis completos.
[ ] A ferramenta rejeita saída com extensão diferente de `.md` ou `.html`.
```

---

## 14. Comandos recomendados para demonstração

Para demonstrar o artefato em modo padrão:

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider mock --verbose
```

Para demonstrar a geração de log de prompt sanitizado:

```powershell
uv run php-secret-scan examples --output reports/relatorio_openai_sem_chave.html --llm-provider openai --llm-model gpt-5.5 --llm-prompt-log logs/llm_prompts.jsonl --verbose
```

---

## 15. Observações finais

A ferramenta implementada neste artefato adota uma abordagem híbrida:

```text
Heurísticas simples
↓
Identificação de linhas candidatas
↓
Sanitização dos trechos suspeitos
↓
Classificação com LLM simulada ou real opcional
↓
Geração de relatório Markdown ou HTML
```

A integração com LLM é opcional. O modo `mock` permite reproduzir os testes sem depender de serviços externos ou chaves de API.

O log de prompt foi incluído para apoiar a auditoria do processo e demonstrar que os valores sensíveis são mascarados antes de eventual envio para uma API externa.
