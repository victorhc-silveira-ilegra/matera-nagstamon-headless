# Engenharia de Software em Python

Diretrizes formais de engenharia de software para o daemon **Nagstamon Headless** cobrindo padrões arquiteturais, tipagem estrita, gestão de ciclo de vida e garantias de qualidade.

## 1. Princípios de Engenharia e Boas Práticas

1. **Ausência de Comentários no Código**: O código-fonte em Python não deve conter comentários explicativos nem docstrings genéricas. A clareza decorre de nomenclatura expressiva, granularidade adequada de funções e contratos estritos.
2. **Tipagem Estrita (`mypy --strict`)**: Todas as assinaturas de funções, métodos e atributos de classe possuem anotações de tipo explícitas. Tipos genéricos como `Any` ou casts inseguros são sumariamente rejeitados.
3. **Imutabilidade e Encapsulamento**: Estruturas de dados são representadas prioritariamente por `dataclasses` congeladas (`frozen=True`) ou NamedTuples quando aplicável.
4. **Isolamento de Efeitos Colaterais**: Operações de entrada/saída (I/O), resolução de relógio do sistema e acessos a rede residem exclusivamente em adaptadores da camada de infraestrutura.

## 2. Portas e Adaptadores (Ports & Adapters)

Na camada de aplicação, todas as dependências externas são modeladas como protocolos puros (`typing.Protocol`), sem herança de classes base abstratas (ABCs) pesadas:

| Porta (Application) | Adaptador Concreto (Infrastructure) | Finalidade Operacional |
| :--- | :--- | :--- |
| `ServerConfigPort` | `IniServerConfigAdapter` | Leitura e atualização de arquivos de servidor `.conf` estilo Nagstamon |
| `MonitorClientPort` | `CompositeMonitorClient` | Polling paralelo a múltiplos servidores com balanceamento assíncrono |
| `MonitorProbePort` | `HttpMonitorProbeAdapter` | Validação de conectividade HTTP (2xx) para comandos de ping |
| `AlertSinkPort` | `StdoutAlertSink` / `GoogleChatHttpAdapter` | Publicação unificada de snapshots em terminal e chat |
| `AlertDispatchLedgerPort` | `FileAlertDispatchLedger` / `InMemoryAlertDispatchLedger` | Gestão de deduplicação transacional persistente |
| `AlertSoundPort` | `PopenAlertSoundAdapter` | Disparo não-bloqueante de alertas sonoros locais |
| `ClockPort` | `SystemClock` | Abstração do relógio do sistema para garantia de testes determinísticos |

## 3. Serviços de Domínio e Políticas

### 3.1 Classificação de Carência (Hold-Down Matrix)

O serviço `AlertHoldService` (`domain/services/alert_hold.py`) determina a latência mínima de disparo com base na severidade e semântica do incidente:

| Criticidade | Padrões de Alarme Reconhecidos | Carência Padrão |
| :--- | :--- | :--- |
| **Muito Crítico** | Hosts DOWN, partições cheias (`Disk Root`, `All disks`), certificados TLS expirando, falhas críticas de infraestrutura e serviços bancários | 10 min (`FILTER_HOLD_FAST_SECONDS=600`) |
| **Mediano** | Demais ocorrências classificadas como `CRITICAL` | 15 min (`FILTER_HOLD_CRITICAL_SECONDS=900`) |
| **Baixo** | Ocorrências com severidade `WARNING`, métricas oscilantes de CPU, memória, latência de rede e saturação de fila | 20 min (`FILTER_HOLD_WARNING_SECONDS=1200`) |
| **Informativo** | Ocorrências `INFO` ou sem início conhecido | Descarte imediato |

### 3.2 Filtragem de Ruído (`AlertFilterPolicy`)

O serviço de filtragem reproduz fielmente as regras de descarte da interface gráfica do Nagstamon 3.16.2:
- Alertas já reconhecidos no monitor (`acknowledged=True` ou silenciados por `silenced_by`).
- Alertas com notificações desativadas no monitor (`notifications_enabled=False` ou flag `nd.gif`).
- Alertas em manutenção programada / downtime (`in_maintenance=True`).
- Alertas em estado transitório / soft state (`is_soft_state=True`, e.g. tentativa `1/3` ou estado `pending`).
- Serviços ruidosos correspondentes a `FILTER_SERVICES_REGEX` (padrão `^(PodPending\s*|\s*KubeContainerWaiting)$`).
- Incidentes de longa duração correspondentes a `FILTER_DURATION_REGEX` (padrão `([4-9]|\d{2,})d`) ou com duração igual/superior a `FILTER_DURATION_MAX_SECONDS` (padrão 345600s / 4 dias).
- Alarmes com início indeterminado ou anterior à janela estipulada (salvo quando `WINDOW_ALLOW_PAST_ACTIVE_ALERTS=true`).
- Ruídos transitórios e probes de debug de legado.
- Alertas de ferramentas auxiliares de Kubernetes: namespaces de logging (`*-logging`, `logging`), backup (`*-velero`, `velero`), sistema de nós e certificados (`kube-system`, `cert-manager`).
- Alertas secundários/cascata de Kubernetes em `WARNING` (`KubeDeploymentReplicasMismatch`, `KubeDaemonSetRolloutStuck`, `KubeJobNotCompleted`).
- Preservação estrita de falhas de aplicação de negócio: `CrashLoopBackOff`, `ImagePullBackOff` / `PodBackoffDetected`, `TargetDown` e `OOMKilled`.

### 3.3 Projeção Canônica (`AlertViewService`)

O formatador `domain/services/alert_view.py` usa o mesmo texto puro no terminal
e no Google Chat, com rótulos em negrito. Cada alerta tem um campo por linha,
sem títulos de seção ou linhas vazias internas. Cliente, Status e Ambiente são
sempre as três primeiras linhas. O cliente aparece com nome legível em caixa
alta; o campo Monitor mantém o identificador técnico original.

```text
*Cliente:* <NOME_LEGIVEL_EM_CAIXA_ALTA>
*Status:* <STATUS_NORMALIZADO>
*Ambiente:* <AMBIENTE>
*Monitor:* <NOME_TECNICO_ORIGINAL>
*Serviço:* <NOME_DO_SERVICO>
*Host:* <NOME_DO_HOST>
*Detalhes:* <MENSAGEM_DO_ALARME>
*Início do alarme:* <DD/MM/AAAA - HH:MM:SS>
*Horário do envio:* <DD/MM/AAAA - HH:MM:SS>
*Duração no Nagstamon:* <DURACAO_NAGSTAMON>
*Fuso horário:* <FUSO_CONFIGURADO>
*Criticidade SLA:* <CRITICIDADE_SLA>
*Tempo decorrido (SLA):* <TEMPO_DECORRIDO_SLA>
*ID do incidente:* <ID_INCIDENTE_SLA>
```

Os nomes de clientes são resolvidos por `domain/services/client_names.py`,
conforme o [catálogo de clientes](clientes.md). Esse serviço puro não lê arquivos
nem configurações locais. O catálogo distingue prefixos completos e permite o
prefixo técnico `alertmanager-`. Nomes desconhecidos preservam o identificador
completo em caixa alta. A alteração é visual: nomes dos monitores, IDs,
fingerprints e chaves de thread não são modificados.

Os detalhes técnicos, o nome do serviço, o host e o ID não são abreviados.
A sanitização de marcação nos valores preserva os negritos dos rótulos.
Quebras de linha embutidas nos valores são substituídas por espaços para manter
o bloco compacto. `Tempo decorrido (SLA)` informa minutos inteiros desde o início
do alarme até o ciclo, não tempo excedido após a carência. Múltiplos alertas
mantêm blocos completos separados por uma linha em branco, ordenados por severidade.

## 4. Estratégia de Testes e Qualidade

- **Cobertura Integral (100% Branch Coverage)**: A suíte executada via `pytest --cov` audita todas as linhas e caminhos condicionais. Nenhum código entra em produção sem teste unitário correspondente.
- **Isolamento de Ambiente**: Os testes configuram `NAGSTAMON_DISABLE_DOTENV=1`, garantindo que variáveis da máquina do desenvolvedor não interfiram nos resultados.
- **Transposição de IO**: Chamadas de rede utilizam `httpx.MockTransport` para emulação determinística de códigos HTTP e payloads heterogêneos.

## 5. Entrypoints e Execução

- **Worker de Produção**: `presentation/worker/main.py` (executado por `make app-run` ou binário de console `nagstamon-headless`).
- **Utilitário de Ping**: `presentation/cli/ping.py` (executado por `make app-ping` ou binário `nagstamon-headless-ping`).
- **Execução em Contêiner**: Inicializado via `make docker-up` com monitoramento via `make docker-logs`.
