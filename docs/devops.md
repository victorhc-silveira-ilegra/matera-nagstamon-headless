# DevOps, CI/CD e Automação Contínua

Especificação formal da esteira de Integração Contínua (CI), Entrega Contínua (CD) e governança de qualidade do **Nagstamon Headless**.

## Gates locais e GitHub Actions

O Makefile, os hooks e os jobs de Python, Docker, GitHub e Scripts usam o mesmo orquestrador. Instale Python e Node.js, além de Docker com Compose, `hadolint`, `trivy`, `actionlint` e `gitleaks` no PATH. Rode `make app-install` para preparar as dependências do projeto.

| Comando | Verificação |
| --- | --- |
| `make app-pre-commit` | Instala os hooks de commit, mensagem e push |
| `make app-pre-commit-run` | Lint e Validate em todos os arquivos |
| `make app-pre-push-run` | Segurança, Testes e Build em todos os arquivos |
| `make app-gate AREA=python STAGE=test` | Testes e cobertura de 100% na área selecionada |
| `make app-ci` | Lint, Validate, Segurança, Testes e Build |

No GitHub Actions, Commitlint valida as mensagens em ordem e bloqueia os jobs seguintes se encontrar uma falha. Os jobs de tecnologia param no primeiro step que falhar. PRs e pushes para `main` executam a suíte completa. A release roda somente em push elegível para `main`, após aprovação de todos os jobs. `[skip-cd]` mantém o CI e pula a publicação. O [template de PR](../.github/pull_request_template.md) orienta o registro dos resultados.

O gate Python exige 100% de linhas e desvios. O build gera os pacotes Python e a imagem local `nagstamon-headless:ci`.

## Proteção, documentação e artefatos

O check `CI - Gate obrigatório` exige sucesso explícito de todos os jobs de qualidade para permitir a integração em `main`. A release publica uma tag no commit aprovado e registra o histórico nas notas do GitHub Releases. A branch principal recebe alterações de código pelo fluxo de PR.

Ruff verifica estilo e formato e Vulture verifica código não usado dentro do escopo Python do projeto. Interrogate exige 100% de docstrings nos símbolos públicos da aplicação e das automações. Testes, nomes privados, métodos especiais e funções locais aninhadas ficam fora do escopo de documentação.

Os builds arquivam seus artefatos e inventários de dependências. Em pushes para `main`, o job de proveniência atesta os artefatos e os SBOMs antes da release.

O gate Docker constrói a imagem e faz smoke sem acesso à rede. Trivy bloqueia vulnerabilidades críticas e vulnerabilidades altas com correção disponível. O relatório completo de achados altos e críticos acompanha o artefato do CI.

## Governança de Commits e Release Semântica

- **Conventional Commits**: Padrão obrigatório verificado por hook local do Commitlint (`linters/commitlint.config.mjs`). Commits que não respeitem a especificação são rejeitados antes do push.
- **Semantic Release**:
  - `feat:` gera incremento `minor` de versão.
  - `fix:` gera incremento `patch` de versão.
  - `feat!:`, `fix!:` ou rodapé `BREAKING CHANGE:` geram incremento `major`.
  - Publicação das notas e do histórico de versões no GitHub Releases.
