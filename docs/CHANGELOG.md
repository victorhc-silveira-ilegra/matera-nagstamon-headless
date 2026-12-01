# Changelog

## [1.20.4](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.20.3...v1.20.4) (2026-12-01)

### Bug Fixes

* evita bloqueio por incidentes antigos no ledger e isola thread por envio ([d637038](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/d637038585bed25baac1a92daa4ae4c8a824e372))

## [1.20.3](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.20.2...v1.20.3) (2026-11-30)

### Bug Fixes

* padroniza clientes e mensagens de monitoramento ([6113d78](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/6113d78eb1a456379344f5dccba1bf89e0fc12c8))

## [1.20.2](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.20.1...v1.20.2) (2026-11-30)

### Bug Fixes

* aprimora templates de alertas e corrige resumo do monitor ([90b60f8](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/90b60f83362465893680d3a39bc893b32f1c12b4))

## [1.20.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.20.0...v1.20.1) (2026-11-30)

### Bug Fixes

* valida entrega no Google Chat e exibe logs completos ([b726374](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/b726374c1748e6709b03e31e31519da4dcb34450))

## [1.20.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.19.0...v1.20.0) (2026-11-18)

### Features

* **format:** padroniza datas, remove emojis e aprimora threads ([7135fe1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/7135fe13d23546bc5404818f37c3c34d25ca5f4a))

## [1.19.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.18.0...v1.19.0) (2026-11-18)

### Features

* **chatops:** adiciona threading no gchat, auto-healing, blast radius e circuit breaker ([7eecb64](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/7eecb6446422176e1a374ef8a1c54f034953d262))

## [1.18.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.17.2...v1.18.0) (2026-11-18)

### Features

* **filters:** propaga flags de host e adiciona descarte de checks desativados ([75c425c](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/75c425cf0d4f2b9109ec3c2036075950c1fc296f))

## [1.17.2](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.17.1...v1.17.2) (2026-11-17)

### Bug Fixes

* **dedup:** unifica incident_key em nivel de workload k8s e servico base nagios ([347e690](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/347e690eea171108e98e0f69bd5d34ffe4c8b951))

## [1.17.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.17.0...v1.17.1) (2026-11-17)

### Bug Fixes

* **dedup:** normaliza workload canonico em dedup_key e amplia janela para 4h ([30949e4](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/30949e458e9762c00eb4e322809adaf764707b2b))

## [1.17.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.16.0...v1.17.0) (2026-11-16)

### Features

* **filters:** refina filtro k8s para namespaces auxiliares e sintomas secundarios ([6cd6f6a](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/6cd6f6a23b5939445a531b8b90988f4b79c9ab95))

### Bug Fixes

* **ci:** adiciona fallback resiliente para commits e force push no commitlint ([aa56b27](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/aa56b27801f1daabe89ea68795c558872755646d))

## [1.16.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.15.0...v1.16.0) (2026-11-16)

### Features

* **filters:** alinha filtros de servicos, duracao e estados com nagstamon 3.16.2 ([0caab22](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/0caab22dce11759f7abcd4932fe1e898142a8632))

## [1.15.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.14.1...v1.15.0) (2026-11-09)

### Features

* **ci:** unifica ci local e github actions com bidirecionalidade 100% e comando make app-ci ([cc4ca93](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/cc4ca9334999625daa097baba35870bc2f095a81))

## [1.14.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.14.0...v1.14.1) (2026-11-04)

### Bug Fixes

* **infra:** adiciona tratamento e log semantico de falha de tunel no proxy bridge ([8cf7a82](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/8cf7a829aab1c61793955eb2289e4a19bf1b2721))

## [1.14.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.13.2...v1.14.0) (2026-11-04)

### Features

* **infra:** integra proxy bridge com resolucao de dns local ao docker compose ([400b2de](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/400b2de61d0eb2151196c86f9ae71ac7458d9a5f))

## [1.13.2](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.13.1...v1.13.2) (2026-11-04)

### Bug Fixes

* **infra:** suporte a proxy com resolucao dns no sink do google chat ([67c1245](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/67c12456adb37da873cfda10172e401c0fff35c7))

## [1.13.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.13.0...v1.13.1) (2026-11-04)

### Bug Fixes

* **infra:** resolve dns local em proxy, suporta use_proxy e otimiza probe com stream ([2ec6cd4](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/2ec6cd4c508c70446bf5841f5dca05f7935262b4))

## [1.13.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.12.0...v1.13.0) (2026-10-23)

### Features

* **alertas:** calibra filtros SRE, hold-down e reconciliacao do ledger para Google Chat ([bc786b2](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/bc786b2cf24efc36826bd0fab44fbfcffe2331de))

## [1.12.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.11.0...v1.12.0) (2026-10-23)

### Features

* estende padrao senior de observabilidade para alertas legados e infraestrutura ([79b7a5e](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/79b7a5e5e83329d199a8d984a6d8f1c761726d5f))

## [1.11.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.10.1...v1.11.0) (2026-10-23)

### Features

* revisa matriz de alertas k8s e sre liberando as 4 camadas e silenciando ruidos ([ecca1a9](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/ecca1a919364eb90e37d8e343679676296140504))

## [1.10.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.10.0...v1.10.1) (2026-10-02)

### Bug Fixes

* silencia falsos positivos do sensor falcon mantendo alertas k8s criticos ([d2ebdc5](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/d2ebdc5b3322057bc8f24dc9c972aa83c90d7d7d))

## [1.10.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.9.1...v1.10.0) (2026-09-03)

### Features

* adiciona app-ping e matriz CI/CD crash-first por area ([60b8f36](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/60b8f364d89c97af5195967c2b066f6c683c9e01))

### Bug Fixes

* **ci:** pina pacotes do semantic-release para o generateNotes ([95e8d41](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/95e8d416ceecbf7275772d204d36f0d939bcfc40))

## Unreleased

### Features

* `make app-ping` / `nagstamon-headless-ping`: probe HTTP autenticado (Alertmanager e Nagios CGI) em todos os `*.conf` e grava `enabled=True/False`; usa `HOST_SERVERS_DIR` quando existir para gravar no host com volume Docker `:ro`
* CI/CD matriz crash-first por area (Python/Docker/GitHub/Scripts), pre-commit alinhado com `fail_fast` e commitlint primeiro; documentacao em `docs/devops.md`

## [1.9.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.9.0...v1.9.1) (2026-08-26)

### Bug Fixes

* auto-detecta interface dinamica de vpn no smoke test ([bbf00be](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/bbf00be9105b38490579bdc82d6d515888dd3966))

## [1.9.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.8.0...v1.9.0) (2026-08-26)

### Features

* enriquece snapshot do alerta com ambiente, horarios e metricas de sla/slo ([bfd6fe8](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/bfd6fe8214f2ecfe4db0f29a9eaa61cd67d87799))

## [1.8.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.7.1...v1.8.0) (2026-08-25)

### Features

* permite emitir alertas ativos anteriores ao boot no turno da manha ([74cb1ac](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/74cb1ac3feb2088ac88f436e8b09045551192af0))

## [1.7.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.7.0...v1.7.1) (2026-08-25)

### Bug Fixes

* deduplica alerta por problema ignorando metricas dinamicas ([09032b9](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/commit/09032b937240c9f77efcb6d571f90d0daea9c6be))

## [1.7.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.6.0...v1.7.0) (2026-08-17)

## [1.6.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.5.0...v1.6.0) (2026-08-17)

## Unreleased

- Snapshot enriquecido para Webhook e Logs: exibição dos campos Status, Client, Host, Service, Ambiente, Duração no Nagstamon, Horário do envio (HH:MM:SS), Início do alarme (HH:MM:SS), Status information e dados essenciais de SLA/SLO (Criticidade SLA/Hold, Tempo decorrido em segundos/minutos e ID do Incidente).
- Suporte ao turno da manha: configuracao `WINDOW_ALLOW_PAST_ACTIVE_ALERTS` (default true se `WINDOW_START < 12:00`), permitindo que alertas ativos iniciados na madrugada ou antes do boot sejam despachados no primeiro snapshot sem necessidade de conferencia manual.
- Deduplicacao por problema: `Alert.dedup_key()` remove `desc`/metricas dinamicas (`server`/`alertname`/`app`/`host`), garantindo emissao unica por problema mesmo com variacao de uso de memoria, latencia ou duracao.
- Janela comercial respeita `WINDOW_ENABLED` (default `true`; `false` ignora horario e dias uteis).
- Filtro de ruido Kubernetes (`kubelet` / `k8s` / `kube` / alertname com `pod`).
- Ledger nao republica fingerprint `sent` (uma emissao ate `release` ou apagar o arquivo).
- Arquivo diario em `LOG_DIR` segue o recorte do `make docker-logs` (INFO + snapshot).

## [1.5.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.4.0...v1.5.0) (2026-08-17)

## [1.4.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.3.1...v1.4.0) (2026-08-14)

## [1.3.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.3.0...v1.3.1) (2026-08-14)

## [1.3.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.2.0...v1.3.0) (2026-08-14)

## [1.2.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.1.1...v1.2.0) (2026-08-14)

## [1.1.1](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.1.0...v1.1.1) (2026-08-14)

## [1.1.0](https://github.com/victorhc-silveira-ilegra/matera-nagstamon-headless/compare/v1.0.0...v1.1.0) (2026-08-14)

## Unreleased

- Filtros alinhados ao Nagstamon: ack, hold-down (`FILTER_HOLD_*`) e janela via `.env` (`FILTER_WINDOW_*`, `FILTER_WEEKDAYS` seg–sex). Data/horario/intervalo so em Python.
- Som fail-open (`SOUND_ENABLED`) apos publish de alerta claimed; evento `poll.sound.failed` em WARNING.
- Snapshot stdout em texto (bloco por alerta): Client, Host, Service, Status, Duration, Started, Status information.
- Google Chat: mesma mensagem `text` via `GCHAT_WEBHOOK_URL` (sem card estruturado); ledger persistente (`DEDUP_LEDGER_PATH`) com claim/confirm por alerta; `poll.gchat.failed` libera o fingerprint.
- Parser INI desofusca username/password no formato Nagstamon (zlib/base64/reverse).
- CGI Nagios: parser de tabelas aninhadas (`statusCRITICAL` / `statusCRITICALACK`); janela `FILTER_WINDOW_*` e `FILTER_WEEKDAYS` em `now` e no inicio do alerta (hoje), quando conhecido.
- Snapshot: Duration com espacos normalizados; Started no CGI via duracao, formato BR `DD/MM/YYYY HH:MM:SS`; aspas envolventes do AM removidas; logs no stdout para nao fatiar o snapshot no `docker logs`.
- AM: Host tambem de `pod` e `namespace`. `make docker-logs` segue INFO + snapshot, sem prefixo/timestamps do Compose (`F=0` uma vez; `LEVEL=all` todos os niveis; `T=1` / `P=1` para religar).
- `make docker-smoke`: VPN/proxy + um ciclo real (`docker run` one-shot, `--max-cycles 1`) com os `*.conf` do host; nao disputa o container do `docker-up`.
- Hold-down SRE por criticidade: muito critico 10 min (`FILTER_HOLD_FAST` 600), mediano 15 min (`FILTER_HOLD_CRITICAL` 900), baixo 20 min (`FILTER_HOLD_WARNING` 1200); INFO e sem inicio conhecido nao disparam; tipo ganha de severidade.
- Nao despacha alerta cujo inicio conhecido e anterior ao boot do daemon.
- Snapshot: labels em negrito (markdown do Chat) e colunas alinhadas com NBSP; webhook como mensagem de texto (sem fence monoespaçado / card estruturado).
- Log diario em `logs/nagstamon-YYYY-MM-DD.log` (`LOG_DIR`; tee de stdout/stderr com flush); Docker monta `logs/` no host; `make app-clean` remove logs que nao sejam do dia atual.
- Nomes de config alinhados ao padrao corporativo: `GCHAT_WEBHOOK_URL`, `WINDOW_*` (incluindo `WINDOW_ENABLED`), `REFRESH_INTERVAL_SECONDS` (sem aliases legados).

## 1.0.0 (2026-08-13)

## 1.0.0

- Daemon headless em DDD / hexagonal (Alertmanager + Nagios CGI, filtros Nagstamon, stdout).
- Dedup in-memory (`try_claim`/`release`) e `CycleGuard` contra ciclo sobreposto.
- Logs semanticos: INFO no caminho feliz, WARNING em fail-open/overlap, ERROR em boot ou ciclo quebrado.
- Gates de qualidade Python (Ruff, mypy strict, vulture, pytest 100% branch, bandit, pip-audit).
- Runtime Docker minimo em `infra/docker`.
- CI GitHub Actions (lint, test, security, semantic-release).
