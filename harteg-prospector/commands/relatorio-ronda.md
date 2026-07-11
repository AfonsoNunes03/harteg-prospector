---
description: Mostra o relatório de progresso de uma ronda comercial (chamadas, conceitos, demos)
argument-hint: "[ronda] — opcional, padrão: a ronda mais recente"
---

Reporta o progresso de uma ronda seguindo a skill `rondas-comerciais`.

## Passos

1. Determina o `batch_id` a partir de `$ARGUMENTS`, ou identifica a ronda mais recente em `prospector.db` (maior `batch_id` por data).
2. Lê todos os leads com esse `batch_id` e agrupa por `outreach_strategy`/estado atual:
   - **Cold calls**: quantos com `call_status` ainda `NAO_CONTACTADO`, quantos contactados, quantos com interesse, quantos sem interesse.
   - **Conceitos**: quantos `concept_status` pendente/criado/aprovado.
   - **Demos**: quantas candidatas, quantas aprovadas (`demo_approved`), quantas ainda à espera de revisão humana.
   - **Revisão humana**: quantos por decidir.
   - **Descartados**: contagem e motivos agregados.
3. Não recalcula scores nem altera nenhum registo — é só leitura.

## Saída

Tabela-resumo por grupo (total / feito / pendente) e uma lista dos próximos passos sugeridos
por lead ainda pendente (ex.: "3 leads por ligar", "2 conceitos por aprovar/rejeitar").
