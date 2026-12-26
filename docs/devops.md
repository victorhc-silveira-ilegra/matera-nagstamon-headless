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

O step `Testes | Scripts` bloqueia a esteira se a cobertura global de linhas ou desvios em `app/scripts/` ou `linters/quality/` ficar abaixo de 100%. O GitHub publica os relatórios JSON e XML após a aprovação.

## Proteção, documentação e artefatos

As regras de `main` exigem diretamente os checks de Commitlint, SAST e qualidade das áreas do repositório. No push para `main`, a proveniência depende desses jobs, e a release depende da proveniência. A release publica uma tag no commit aprovado e registra o histórico nas notas do GitHub Releases.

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

## Gates de risco do CI

- Ruff verifica estilo e formato antes da análise de tipos e da higiene do Python. Mypy usa modo estrito, inclusive para as automações. Vulture e Interrogate verificam código morto e docstrings. Radon bloqueia complexidade acima do grau C em símbolos novos e aumentos nas poucas exceções versionadas.
- Gitleaks confere a área preparada para commit e os commits do CI. Bandit roda no gate local e no CI. CodeQL usa a suíte `security-extended`, publica o SARIF no workflow e bloqueia erros ou severidades de segurança a partir de 7.
- Pip-audit bloqueia CVEs instaladas. O inventário versionado rejeita licenças de runtime novas ou desconhecidas.
- O Dependabot abre PRs semanais individuais de versões minor e patch para GitHub Actions e Python. As ações do CodeQL são agrupadas em um único PR de versão para manter `init` e `analyze` na mesma versão. As imagens Docker recebem patches dentro da série atual. Migrações de versão fora dessas faixas passam por PR manual. A política de versões programadas preserva as atualizações de segurança, e todo PR passa pelos mesmos gates.
- Os testes exigem 100% de cobertura nas linhas executáveis alteradas, além dos limiares globais existentes. O gate de mutação exige que os testes eliminem 100% dos mutantes no módulo crítico configurado.
- Mutmut testa os tempos de retenção de alertas. Hadolint, Docker Compose e Trivy verificam o Dockerfile, a configuração e a imagem construída.

### Integração automática de patches

O workflow `dependabot-auto-merge.yml` integra PRs do Dependabot para a
`main` quando todas as atualizações são patches. Ele verifica os metadados
assinados após a conclusão bem-sucedida do CI do PR, confere os checks
obrigatórios e solicita o merge por rebase com o SHA validado. A automação
usa `workflow_run` e consulta apenas a API do GitHub. O disparo manual com
o ID de uma execução de CI classifica o PR sem tentar integrá-lo. O ruleset exige que a branch esteja atualizada e aplica
os checks obrigatórios no momento do merge.

Após confirmar o merge, o workflow envia o evento
`dependabot-patch-merged`. O CI/CD valida que a revisão executada na
`main` contém o commit integrado e roda a esteira completa, incluindo
Proveniência e Release. O disparo explícito cobre a supressão do evento
`push` em merges realizados com o token do workflow.
