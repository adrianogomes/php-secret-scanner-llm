# Guia de Contribuição

Este documento apresenta orientações para contribuir com o projeto `php-secret-scanner-llm`.

O projeto é um artefato acadêmico experimental, desenvolvido no contexto de uma disciplina de curso de mestrado. Portanto, qualquer contribuição deve preservar o caráter didático, simples, reprodutível e seguro da ferramenta.

---

## 1. Escopo das contribuições

São bem-vindas contribuições relacionadas a:

- melhoria da documentação;
- correção de erros;
- refinamento das heurísticas de detecção;
- melhoria dos relatórios Markdown e HTML;
- inclusão de testes;
- melhoria da sanitização de valores sensíveis;
- organização do código;
- melhorias na integração opcional com LLM;
- exemplos fictícios adicionais.

Não devem ser adicionados:

- segredos reais;
- chaves reais de API;
- arquivos `.env`;
- dados de aplicações reais;
- código que envie valores sensíveis completos para APIs externas;
- dependências desnecessárias que aumentem muito a complexidade do MVP.

---

## 2. Preparação do ambiente

O projeto requer Python `>=3.13` e utiliza `uv` para gerenciamento do ambiente e das dependências.

Clone o repositório:

```powershell
git clone <URL_DO_REPOSITORIO>
cd php-secret-scanner-llm
```

Sincronize o ambiente:

```powershell
uv sync
```

Valide a CLI:

```powershell
uv run php-secret-scan --help
```

---

## 3. Fluxo recomendado de contribuição

Crie uma branch específica para a alteração:

```powershell
git checkout -b feature/nome-da-melhoria
```

Implemente a alteração em pequenos commits, com mensagens claras.

Exemplos:

```powershell
git commit -m "docs: adiciona instruções de instalação do uv"
git commit -m "test: adiciona caso para relatório HTML"
git commit -m "fix: corrige sanitização de string de conexão"
```

Antes de submeter a alteração, execute os comandos de validação.

---

## 4. Padrão de código

O projeto busca manter o código:

- simples;
- legível;
- modular;
- compatível com Python `>=3.13`;
- adequado para fins acadêmicos;
- sem dependências desnecessárias.

Sempre que possível:

- use tipagem;
- use funções pequenas;
- mantenha nomes claros;
- evite lógica complexa sem necessidade;
- documente decisões relevantes.

---

## 5. Testes e validação

Execute os testes automatizados:

```powershell
uv run pytest
```

Execute o linter:

```powershell
uv run ruff check
```

Execute a formatação, se necessário:

```powershell
uv run ruff format
```

Execute também o cenário manual principal:

```powershell
uv run php-secret-scan examples --output reports/relatorio.html --llm-provider mock --verbose
```

Os testes manuais de reprodutibilidade estão descritos em:

```text
docs/testes.md
```

---

## 6. Cuidados com segurança

Este projeto trabalha com detecção de possíveis segredos expostos. Por isso, toda contribuição deve seguir cuidados mínimos de segurança.

Não inclua:

- senhas reais;
- tokens reais;
- chaves reais de API;
- credenciais de banco de dados reais;
- arquivos `.env`;
- relatórios contendo segredos reais;
- logs contendo segredos reais.

Os exemplos devem usar apenas valores fictícios e claramente identificados como artificiais.

A integração com LLM deve manter a regra de não enviar valores sensíveis completos para APIs externas. Sempre envie apenas trechos sanitizados.

---

## 7. Relatórios e logs

Os relatórios gerados em `reports/` e logs em `logs/` são artefatos de execução local.

Eles não devem ser versionados, salvo se forem exemplos artificiais cuidadosamente revisados e sem qualquer valor sensível real.

Antes de compartilhar qualquer relatório ou log, revise se os valores estão mascarados.

---

## 8. Documentação

Ao alterar comportamento da ferramenta, atualize também a documentação correspondente.

Arquivos que podem precisar de atualização:

- `README.md`;
- `docs/testes.md`;
- `ROADMAP.md`;
- comentários ou docstrings no código.

Mudanças na CLI devem ser refletidas na seção de uso do `README.md`.

---

## 9. Limitações do projeto

Este projeto é experimental e acadêmico. Ele não deve ser tratado como uma solução profissional completa de auditoria de segurança.

Contribuições devem respeitar esse escopo, evitando transformar o MVP em uma ferramenta excessivamente complexa sem necessidade.

---

## 10. Licença e autorização

Todos os direitos são reservados ao autor e proprietário deste repositório.

Não é permitido o uso comercial deste software, de seu código-fonte, documentação, relatórios, exemplos ou quaisquer partes do projeto sem autorização prévia e expressa do autor.

Contribuições ao projeto não alteram essa condição de licença.
