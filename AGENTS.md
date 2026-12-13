# Diretrizes para agentes — Nagstamon Headless

Projeto: Nagstamon Headless (DDD / Arquitetura Hexagonal) — polling de Alertmanager e Nagios CGI com filtros de alertas efetivos, carência SLA e publicação em múltiplos canais.

## Governança do Repositório

Todas as IAs, agentes autônomos e desenvolvedores devem seguir estritamente as regras de arquitetura, qualidade e convenções estabelecidas em `.agents/rules/` e documentadas em `docs/`.

### Prioridades Absolutas

1. **Arquitetura Hexagonal Estrita**: O código reside em `app/src/` dividido exclusivamente em `domain`, `application`, `infrastructure` e `presentation`. A regra de dependência flui apenas para dentro (detalhes dependem de abstrações; o domínio é isolado e puro).
2. **Gates de 100%**. Mantenha 100% de cobertura de linhas e desvios nas quatro camadas de `app/src/` com pytest-cov, 100% nas linhas executáveis alteradas e 100% dos mutantes eliminados com Mutmut em `app/src/domain/services/alert_hold.py`. Use testes unitários e de integração para alterações de comportamento.
3. **Higiene do Python 3.13**. Use Ruff em modo de verificação, `mypy --strict`, Vulture, Radon e Interrogate. O gate exige 100% de docstrings concisas nos símbolos públicos do escopo configurado. Preserve o limite de 300 linhas por arquivo em `app/src/` e o orçamento de complexidade versionado.
4. **Conventional Commits em Português**: Todo commit deve aderir estritamente ao padrão de Conventional Commits, escrito em português brasileiro (ex.: `feat: ...`, `fix: ...`, `refactor: ...`, `test: ...`, `docs: ...`).
5. **Configuração Unificada via Ambiente**: Parâmetros de execução são injetados exclusivamente via variáveis de ambiente carregadas de `.env` pela infraestrutura (`Settings`). Mantenha segredos e URLs de webhook fora de código, logs e commits.
6. **Sincronização de Documentação**: Qualquer alteração arquitetural, contratual ou comportamental deve ser imediatamente refletida na documentação correspondente em `docs/`.
7. **Observabilidade e Logs Semânticos**:
   - `INFO`: Apenas eventos operacionais chave (inicialização, primeiro ciclo, sumário de ciclo com alertas encontrados, publicação com sucesso).
   - `WARNING`: Falhas parciais que admitem continuidade (fail-open de servidor, timeouts tolerados, descarte por validação).
   - `ERROR`: Falhas críticas que impedem o ciclo de execução ou quebram a integridade do processo.
   - O domínio e a aplicação não realizam chamadas de logging nem acessam bibliotecas de infraestrutura. Ciclos ociosos não devem emitir logs de início/fim ruidosos.
   - Logs são gravados em stdout e em arquivo diário gerenciado em `LOG_DIR` (`logs/nagstamon-YYYY-MM-DD.log`).
8. **Paridade Canônica de Snapshots**: O texto emitido no terminal (`stdout`) e a mensagem transmitida via webhook do Google Chat compartilham rigorosamente a mesma formatação em texto puro definida em `domain/services/alert_view.py`. Deduplicação persistente via ledger transacional (`claim` -> `confirm` -> `release`) utilizando fingerprint SHA-256 (`server`/`alertname`/`app`/`host`).
9. **Filtros Temporais, Carência SLA e Filtros Nagstamon 3.16.2**:
   - Resolução de data/hora exclusivamente em Python sobre `starts_at` ou parse de `duration_str`.
   - Janela comercial controlada por `WINDOW_*` (`WINDOW_ALLOW_PAST_ACTIVE_ALERTS=true` padrão para capturar incidentes ativos pré-existentes ao boot).
   - Carência de hold-down por criticidade/severidade: Muito Crítico = 10 min (`FILTER_HOLD_FAST_SECONDS`), Mediano/Crítico = 15 min (`FILTER_HOLD_CRITICAL_SECONDS`), Baixo/Warning = 20 min (`FILTER_HOLD_WARNING_SECONDS`). Alertas com severidade `info` ou com instante de início indeterminado são sumariamente descartados.
   - Filtros idênticos ao Nagstamon GUI: descarte incondicional de serviços `PodPending` e `KubeContainerWaiting` (`FILTER_SERVICES_REGEX`), descarte de alertas antigos com 4 dias ou mais (`FILTER_DURATION_REGEX=([4-9]|\d{2,})d` e `FILTER_DURATION_MAX_SECONDS=345600`), descarte de estados transitórios (*soft states*), manutenção programada/downtime e notificações desativadas.

## Contrato da esteira

Rode `make app-ci` para a validação completa na ordem Lint → Validate →
Segurança → Testes → Build. Para uma etapa, use `make app-gate AREA=<área> STAGE=<etapa>`.
O hook de commit roda Lint e Validate. O `commit-msg` roda Commitlint sobre a
mensagem real, e o `pre-push` roda Segurança, Testes e Build. No CI, Commitlint
precede os jobs por tecnologia. Confira o fluxo em [DevOps](docs/devops.md).
Cada etapa encerra na primeira falha inesperada.

## Comandos Operacionais

```bash
# Instalação de dependências em ambiente virtual
make app-install

# Quality gates de código e segurança
make app-lint
make app-security
make app-test
make app-ci

# Diagnóstico de conectividade contra os servidores monitorados
make app-ping

# Ciclo de vida Docker
make docker-up
make docker-smoke
make docker-logs
make docker-down
```

## Regras e referências do projeto

- Regras arquiteturais e governança: `.agents/rules/`
- Manual de arquitetura do sistema: `docs/arquitetura.md`
- Estrutura completa de diretórios: `docs/structure.md`
- Padrões de desenvolvimento em Python: `docs/engineering-python.md`
- Padrões de logging e observabilidade: `docs/engineering-logging.md`
- Contrato dos alertas e paridade dos canais: [docs/mensagens.md](docs/mensagens.md).
- Engenharia de contêineres: `docs/infra-docker.md`
- Matriz de CI/CD e automação: `docs/devops.md`

## Escopo e Limitações

- Não utilizar nem portar a interface gráfica desktop Qt do Nagstamon original.
- Não implementar drivers para sistemas de monitoramento além de Alertmanager e Nagios CGI.
- Não rotear alertas para ferramentas de ticketing além dos canais canônicos homologados (stdout e Google Chat).

## Skills globais por atividade

Carregue as skills pelo nome no catálogo do assistente. O diretório canônico é
`~/.gemini/config/skills/<nome>/SKILL.md`, disponível no Codex pelo alias
`~/.codex/skills/`. Onde houver entradas em `~/.agents/skills/`, elas também
são globais. Se uma skill aplicável não estiver disponível, informe a ausência
e siga este contrato e os gates versionados. Use as skills conforme a tarefa
e as permissões da sessão.

| Atividade | Skills globais |
|---|---|
| Arquitetura e descoberta | `ddd-hexagonal-architect`, `domain-driven-design`, `brainstorming`, `grill-me` |
| Planejamento e depuração | `using-superpowers`, `writing-plans`, `executing-plans`, `systematic-debugging`, `using-git-worktrees`; para delegação autorizada, `subagent-driven-development` e `dispatching-parallel-agents` |
| Implementação | `python-pro`, `bash-scripting` |
| Testes, cobertura e mutação | `test-driven-development`, `zero-defect-quality-gate`, `python-testing-patterns`, `pytest-skill` |
| CI/CD e artefatos | `github-actions`, `github-actions-templates`, `docker-management`. Para tarefas em GitLab, use `gitlab-ci` e `gitlab-ci-patterns`. |
| Segurança e cadeia de suprimentos | `api-security`, `threat-modeling`, `threat-modeling-expert`, `sbom-supply-chain`, `supply-chain-security`, `supply-chain-risk-auditor`. Use `vulnerability-scanner` e `web-security-testing` em verificações defensivas no escopo autorizado. Consulte `linux-privilege-escalation` para revisão defensiva de permissões. |
| Nuvem e observabilidade | `prometheus-grafana`, `incident-response`. Para tarefas com Terraform no provedor aplicável, use `terraform-specialist`, `terraform-skill`, `terraform-azure` ou `terraform-gcp`. |
| Revisão e entrega | `code-review`, `requesting-code-review`, `receiving-code-review`, `verification-before-completion`, `finishing-a-development-branch`, `handoff`. Use `caveman` apenas quando for solicitado um estilo de resposta conciso. |
