---
name: nagstamon-alert-view
description: Diretrizes formais para renderização do snapshot de alerta em texto puro idêntico para stdout e Google Chat
---

# Skill: Nagstamon Alert View

Esta habilidade orienta a implementação, manutenção e teste da renderização de alertas consolidada pelo serviço de domínio `domain/services/alert_view.py`.

## Princípios Arquiteturais

1. **Paridade Absoluta**: O snapshot impresso no terminal (`stdout`) e a mensagem transmitida via webhook do Google Chat compartilham 100% do mesmo texto e formato.
2. **Mensagem em Texto Puro**: O Google Chat consome a API padrão enviando JSON `{"text": "..."}`. Não são utilizados cards estruturados, blocos visuais customizados nem emojis informais.
3. **Imutabilidade e Idempotência**: Dada a mesma entidade `Alert` e instante temporal de referência (`now`), a projeção do snapshot produz sempre a mesma string.

## Layout Canônico do Alerta

Cada alerta formatado deve seguir rigorosamente a seguinte estrutura de campos:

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

Entre múltiplos alertas, uma linha em branco separa os blocos completos.
Cada alerta contém um campo por linha, sem títulos de seção nem linhas vazias internas.
Cliente, Status e Ambiente são sempre as três primeiras linhas. O ID e os
detalhes técnicos são preservados sem abreviação ou interpretação; quebras de
linha nos valores são substituídas por espaços.

## Extração e Mapeamento de Metadados

1. **Cliente / Servidor**: Nome legível em caixa alta, resolvido por `domain/services/client_names.py` com correspondência por prefixo delimitado. O catálogo está documentado em `docs/clientes.md`. O nome técnico original é mantido no campo Monitor e nas chaves do incidente.
2. **Ambiente**: Inferido a partir do hostname, monitor host ou tags (`PRD`, `HML`, `DEV`, `SBM`, `LEGADOS`).
3. **Início do Alarme**:
   - `starts_at` nativo (Alertmanager RFC 3339).
   - Se ausente ou Nagios CGI legado, parse de `duration_str` retroagindo a partir do instante do ciclo (`now - duration`).
   - Se indeterminado: o alerta deve ser descartado pelo filtro de carência e jamais emitido no snapshot.
4. **Criticidade SLA e Prazos**:
   - Mapeada segundo a tabela operacional de severidades e serviços.
   - `Tempo decorrido (SLA)` apresenta os minutos inteiros decorridos desde o início do alarme até o ciclo; não representa tempo excedido após a carência.
   - `ID do Incidente (SLA)` projeta identificador estável para abertura e correlação de chamados.

## Resolução e status operacional

Os templates de `domain/services/operational_view.py` seguem o mesmo formato
compacto: um campo por linha e todos os rótulos em negrito. A resolução começa
por Cliente em caixa alta, Status RESOLVIDO e Ambiente; o intervalo informa tempo
desde o envio do alerta, com singular/plural correto. O status operacional é
global, começa por Status e Aplicação e não é associado a um cliente.

O catálogo completo dos três tipos e da variação agrupada está em
`docs/mensagens.md`. Use os mesmos formatadores e a mesma sanitização de valores
para preservar a paridade entre stdout e Google Chat. Dados ausentes usam `--`.

O ID mostrado na resolução de novos alertas deve ser igual ao apresentado no
envio inicial. Guarde-o como metadado de exibição separado da chave interna.
Registros legados sem esse metadado apresentam Referência do registro, sem
rotular a chave interna como se fosse o ID exibido na mensagem original.

Preserve também o ambiente apresentado no alerta nos metadados do novo envio,
para reutilizá-lo na resolução sem depender dos sufixos do nome do monitor.

O status operacional lista apenas os clientes com alertas, com nomes legíveis
únicos em caixa alta e ordem alfabética, incluindo alertas já deduplicados.
Não inclui linhas Alerta N, prévias individuais ou detalhes de serviço e host.
Sem alertas elegíveis, Clientes com alertas informa Nenhum.
