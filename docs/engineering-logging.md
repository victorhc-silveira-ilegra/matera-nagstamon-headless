# Engenharia de Observabilidade e Logging Semântico

Diretrizes e especificações técnicas de observabilidade e emissão de logs estruturados no **Nagstamon Headless**.

## 1. Princípios de Observabilidade

1. **Separação entre Sink e Log**: O snapshot de alertas exibido no terminal (`stdout`) é a saída funcional do produto (`AlertSinkPort`), não uma linha de log. Os eventos de log fornecem contexto operacional (ciclos, conexões e publicações) e nunca devem poluir nem quebrar o snapshot funcional.
2. **Semântica e Rastreabilidade**: Cada linha de log emite um evento canônico tipado (`event=<dominio>.<acao>`) acompanhado de metadados estruturados em formato chave-valor (`text`) ou JSON (`json`).
3. **Silêncio Operacional em Ciclos Ociosos**: Ciclos de monitoramento que não encontram novos incidentes operam em completo silêncio após o ciclo inicial (heartbeat), evitando poluição de disco e ferramentas de agregação.
4. **Isolamento de Camadas**: Entidades de domínio e casos de uso da aplicação não possuem referências a loggers. A observabilidade é exercida exclusivamente na camada de apresentação e adaptadores de infraestrutura.

## 2. Níveis de Log e Critérios de Aplicação

| Nível | Critério de Disparo | Exemplo Prático |
| :--- | :--- | :--- |
| **INFO** | Marcos operacionais relevantes do fluxo normal | Inicialização do daemon (`worker.started`), heartbeat do primeiro ciclo, publicação bem-sucedida de incidente |
| **WARNING** | Degradação tolerada com continuidade operacional (fail-open) | Falha transitória de consulta a um servidor isolado (`monitor.fetch.failed`), overlap de ciclo evitado, webhook indisponível |
| **ERROR** | Falhas que impedem a execução do serviço | Erro fatal de inicialização (`worker.boot.failed`), falha irrecuperável no loop do processo |
| **DEBUG** | Detalhes diagnósticos aprofundados | Rastreamento de pilha de exceções (`exc_info`) durante investigação técnica |

## 3. Catálogo Canônico de Eventos

| Evento | Nível | Componente Emissor | Significado |
| :--- | :--- | :--- | :--- |
| `worker.started` | INFO | `presentation/worker` | Daemon inicializado com parâmetros de configuração |
| `worker.boot.failed` | ERROR | `presentation/worker` | Parâmetros de ambiente corrompidos ou inválidos |
| `poll.cycle.started` | INFO | `presentation/worker` | Início do primeiro ciclo de polling (heartbeat) |
| `poll.cycle.finished` | INFO | `presentation/worker` | Ciclo concluído com sucesso contendo novos alertas ou no heartbeat |
| `poll.cycle.failed` | ERROR | `presentation/worker` | Exceção não tratada na execução do ciclo |
| `poll.cycle.skipped_in_flight` | WARNING | `worker/cycle_guard` | Ciclo suprimido pois a execução anterior ainda está ativa |
| `poll.sink.published` | INFO | `StdoutAlertSink` | Snapshot impresso no terminal |
| `poll.gchat.published` | INFO | `GoogleChatHttpAdapter` | API confirmou a mensagem; inclui `http_status`, `message_name` e a `thread_key` solicitada |
| `poll.gchat.failed` | WARNING | `GoogleChatHttpAdapter` | Falha de rede, HTTP sem sucesso ou resposta sem confirmação válida da mensagem |
| `poll.sound.failed` | WARNING | `PopenAlertSound` | Falha ao invocar binário de reprodução de áudio |
| `monitor.fetch.failed` | WARNING | Adapters HTTP | Erro de conexão ou HTTP 5xx ao consultar um servidor específico |
| `monitor.config.failed` | WARNING | `IniServerConfig` | Arquivo de servidor corrompido ou inacessível |
| `monitor.config.empty` | WARNING | `presentation/worker` | Nenhum servidor ativo encontrado para monitoramento |
| `monitor.ping.started` | INFO | `presentation/cli/ping` | Início da rotina de diagnóstico de servidores |
| `monitor.ping.finished` | INFO | `presentation/cli/ping` | Conclusão do diagnóstico com balanço de conectividade |
| `monitor.ping.failed` | WARNING | `presentation/cli/ping` | Servidor inacessível durante o probe pontual |

## Mensagem de status operacional

O heartbeat usa o mesmo texto puro no terminal e no Google Chat. Os campos são
calculados a partir do ciclo, sem declarar ausência de incidentes nem sucesso de
conectividade a partir de constantes ou da quantidade de configurações.

```text
*Status:* MONITORAMENTO EM EXECUÇÃO
*Aplicação:* Nagstamon Headless
*Verificação:* 30/11/2026 - 16:11:02
*Fuso horário:* America/Sao_Paulo
*Janela de notificações:* 13:30 às 18:30
*Monitores configurados:* 95
*Alertas elegíveis:* 3
*Alertas enviados neste ciclo:* 0
*Critério:* Alertas após filtros e carência SLA.
*Clientes com alertas:* COOPERCARD, MERCADO BITCOIN, TRAVELEX
```

- **Monitores configurados**: quantidade de monitores habilitados no ciclo;
  não representa uma contagem de consultas bem-sucedidas.
- **Alertas elegíveis**: quantidade após filtros, carência e correlação,
  antes da deduplicação. Não inclui alertas ainda em carência ou suprimidos.
- **Alertas enviados neste ciclo**: quantidade de alertas cuja publicação nos
  canais configurados terminou com sucesso. Duplicatas e envios com falha não
  aumentam esse total. Heartbeat e mensagens de resolução não entram na contagem.
- **Verificação e janela**: horário do ciclo e limites carregados da configuração,
  apresentados no fuso configurado; não são valores fixos do template.

Clientes com alertas lista os nomes legíveis únicos em caixa alta e ordem
alfabética, com base nos mesmos alertas efetivos usados na contagem de elegíveis,
após filtros e correlação e antes da deduplicação. Clientes com alertas já
enviados continuam na lista mesmo quando o total de novos envios é zero.
Sem alertas elegíveis, o campo informa Nenhum. O status não lista serviços,
hosts ou alertas individuais; esses detalhes pertencem às mensagens de incidente.

A emissão mantém a periodicidade existente no início e no fim da janela; não
há mensagens de status adicionais a cada ciclo ocioso.

## Mensagem de resolução

A resolução mantém cliente em caixa alta, status e ambiente nas três primeiras
linhas, rótulos em negrito e um campo por linha, sem separadores internos.

```text
*Cliente:* TRAVELEX
*Status:* RESOLVIDO
*Ambiente:* HML
*Monitor:* travelex-hml-mp-s
*Alvo:* backoffice_tomcat
*Detalhes:* Alerta ausente na coleta atual do monitor.
*Resolução detectada em:* 30/11/2026 - 16:11:02
*Tempo desde o envio do alerta:* 1 minuto
*Fuso horário:* America/Sao_Paulo
*ID do incidente:* <ID_EXIBIDO_NO_ALERTA_ORIGINAL>
```

O horário informa quando o ciclo detectou a ausência do alerta. O intervalo é
calculado a partir do envio registrado no ledger, não do início do alarme.
Valores ausentes ou negativos aparecem como `--`; zero minutos aparece como
`menos de 1 minuto`; um minuto usa singular e os demais usam plural.
Novos envios guardam também o identificador exibido ao usuário, reutilizado na
resolução sob o rótulo ID do incidente. Registros anteriores sem esse dado usam
Referência do registro para a chave interna, com separadores NUL convertidos em
barras apenas para exibição. Fingerprint, chave interna e thread permanecem
intactos. O alvo pode ser um host ou uma aplicação normalizada; por isso o rótulo
é Alvo.

O ambiente exibido no envio também é preservado nos metadados de novos alertas
e reutilizado na resolução. Registros anteriores sem esse metadado usam a
inferência pelo monitor e alvo; a ausência de informação permanece como `--`.

O [catálogo de mensagens](mensagens.md) documenta todos os caminhos de publicação.

## 4. Gestão de Logs em Disco (Daily Tee)

Uma resposta HTTP 2xx só confirma a publicação quando o JSON contém `name` no
formato `spaces/{space}/messages/{message}`. Respostas vazias, HTML ou JSON sem
esse identificador geram `poll.gchat.failed` com `error_type=invalid_response`.
Para incidentes ativos, a falha libera o claim do ledger para nova tentativa no
próximo ciclo. O corpo bruto da resposta nunca é registrado.

O identificador `message_name` permite rastrear a mensagem aceita pela API;
essa confirmação não atesta leitura nem recebimento de uma notificação pelo
usuário. Incidentes com a mesma `thread_key` podem aparecer como respostas em
uma thread existente. Consulte também as threads do espaço ao investigar uma
publicação confirmada. `make docker-logs` exibe todos os níveis emitidos pela aplicação, incluindo
avisos e erros, e acompanha novos registros em tempo real. Use `F=0` para
consultar o histórico sem acompanhar novas linhas.

O sistema implementa o espelhamento de fluxos (`tee`) gravando continuamente em arquivos diários no diretório configurado por `LOG_DIR` (padrão `logs/`):
- **Nomenclatura**: `nagstamon-YYYY-MM-DD.log`, respeitando o fuso horário corporativo configurado em `WINDOW_TIMEZONE`.
- **Filtro de Ruído**: O arquivo diário registra estritamente os eventos em nível `INFO` e os snapshots de alertas emitidos, descartando linhas ruidosas de debug ou warnings isolados. Esse recorte é específico do arquivo diário; `make docker-logs` exibe todos os níveis presentes na saída do contêiner.
- **Higienização Automática**: O comando `make app-clean` remove arquivos de datas retroativas, mantendo unicamente o log do dia corrente e o marcador `.gitkeep`.

## 5. Medidas de Proteção e Sanitização de Dados Sensíveis

- **Redação de URLs Corporativas**: Parâmetros de consulta e tokens embutidos em query strings (ex.: webhooks do Google Chat) são mascarados com `?***` antes da gravação.
- **Supressão de Bibliotecas Terceiras**: Os emissores de bibliotecas de transporte HTTP (`httpx`, `httpcore`, `urllib3`) são fixados em nível `WARNING`, impedindo vazamento de cabeçalhos de autorização ou dados brutos em nível `INFO`.
- **Ausência de Payloads Crus**: O sistema nunca descarrega JSONs brutos de resposta ou HTMLs de monitoramento nos logs de produção.
