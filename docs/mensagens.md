# Mensagens publicadas no Google Chat

O fluxo do worker publica três tipos de mensagem e uma variação de alerta.
Todas usam texto puro com rótulos em negrito no formato `*Rótulo:* valor`,
um campo por linha e nenhum título ou linha vazia dentro do bloco. Os mesmos
textos são emitidos no terminal. Somente o agrupamento de vários alertas em um
snapshot mantém uma linha vazia entre blocos completos.

| Mensagem | Origem | Comportamento |
| :--- | :--- | :--- |
| Alerta de incidente | `render_effective_alerts` | Cliente, Status e Ambiente primeiro; nome técnico, serviço, host, detalhes, horários e SLA preservados. |
| Alerta agrupado por host | `correlate_blast_radius` e `render_effective_alerts` | Mesmo template de incidente; detalhes informam quantidade de alertas e serviços envolvidos. |
| Resolução | `render_resolved_alert` | Cliente, Status RESOLVIDO e Ambiente primeiro; alvo, instante de detecção, intervalo desde o envio e ID do registro. |
| Status operacional | `render_heartbeat` | Situação do processo, aplicação, verificação, janela e contagens reais do ciclo. É global, sem atribuição a um cliente específico. |

## Alerta de incidente e agrupamento

O template completo está em [engineering-python.md](engineering-python.md).
O campo Cliente segue o [catálogo de clientes](clientes.md), sempre em caixa
alta. Monitor mantém o nome técnico. A apresentação não muda os IDs,
fingerprints, estados do ledger ou as chaves de thread.

Exemplo dos detalhes de um alerta agrupado:

```text
*Detalhes:* Detectados 7 alertas simultâneos no host node-01. Serviços envolvidos: Service_0, Service_1, Service_2, Service_3, Service_4 (+2 outros)
```

O agrupamento informa correlação, sem afirmar uma causa raiz. O resumo mantém
o limite existente de cinco nomes de serviços, indicando os demais no contador.

## Resolução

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

A ausência do alerta na coleta é o evento observado pelo processo. O texto não
atesta uma inspeção independente da aplicação. O intervalo disponível é o tempo
desde o envio registrado no ledger; não é a duração total do incidente nem o
tempo excedido após a carência SLA. A resolução mantém a thread do alerta.
Dados indisponíveis aparecem como `--`. O ID do incidente é o mesmo mostrado
na mensagem inicial, persistido separadamente nos metadados do novo envio.
Registros legados que não guardam esse ID exibem a chave interna sob o rótulo
Referência do registro; seus separadores NUL são apresentados como barras.
O identificador interno, fingerprint e thread permanecem intactos.

## Status operacional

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

Clientes com alertas lista os nomes legíveis únicos em caixa alta e ordem
alfabética, com base nos mesmos alertas efetivos usados na contagem de elegíveis,
após filtros e correlação e antes da deduplicação. Clientes com alertas já
enviados continuam na lista mesmo quando o total de novos envios é zero.
Sem alertas elegíveis, o campo informa Nenhum. O status não lista serviços,
hosts ou alertas individuais; esses detalhes pertencem às mensagens de incidente.

As contagens mantêm a semântica descrita em
[engineering-logging.md](engineering-logging.md). Não há cliente nem ambiente
específico para o status global. O heartbeat é enviado sem chave de thread.
A alteração do template não muda sua periodicidade.

Logs como `worker.started`, `poll.gchat.published`, falhas de coleta e falhas de
webhook pertencem à observabilidade; o fluxo atual não os envia como mensagens
ao Google Chat. Não há outro template de mensagem automática no worker.

O ambiente exibido no envio também é preservado nos metadados de novos alertas
e reutilizado na resolução. Registros anteriores sem esse metadado usam a
inferência pelo monitor e alvo; a ausência de informação permanece como `--`.
