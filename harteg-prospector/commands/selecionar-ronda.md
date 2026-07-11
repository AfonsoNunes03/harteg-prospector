---
description: Seleciona o lote de leads para a próxima ronda comercial (chamadas, conceitos, demos)
argument-hint: "--limite N [--sem-site|--site-fraco] [--cidade Nome]"
---

Monta a próxima ronda comercial seguindo a skill `rondas-comerciais`.

## Passos

1. Lê `prospector.db` e `prospector-config.json`. Determina os filtros a partir de `$ARGUMENTS`:
   - `--limite N` (padrão: 10, se omitido).
   - `--sem-site` / `--site-fraco` (filtra por `opportunity_type`; omitido = todos os tipos qualificados).
   - `--cidade Nome` (filtra por `cidade`).
2. Seleciona candidatos: leads com `status` ativo (não `descartado`/`fechado`) e sem `batch_id` ainda atribuído nesta ronda, ordenados por `opportunity_score` decrescente, até ao `--limite`.
3. Separa a seleção em 5 grupos, seguindo a skill `rondas-comerciais`:
   - **Cold calls** (`outreach_strategy = CALL_FIRST`)
   - **Conceitos rápidos** (`outreach_strategy = CONCEITO_FIRST`, até ao máximo configurado — padrão 10)
   - **Demos candidatas** (`outreach_strategy = DEMO_FIRST`, até ao máximo configurado — padrão 5, **todas marcadas para revisão humana**)
   - **Revisão humana** (`outreach_strategy = HUMAN_REVIEW` ou `human_review_required = true`)
   - **Descartados** (`discard_reason` preenchido — não entram na ronda, só ficam no relatório)
4. Atribui `batch_id` (formato `ronda-AAAAMMDD-N`) e `batch_priority` (posição no ranking) a cada lead selecionado (exceto descartados) — upsert em `prospector.db`.

## Saída

Apresenta os 5 grupos em tabelas separadas (nome, cidade, score, motivo) e o total de cada
grupo. Lembra os máximos configurados (não são metas obrigatórias, são tetos) e sugere os
próximos comandos: `/preparar-chamada [cliente]` para o grupo de chamadas, `/criar-conceito
[cliente]` para o grupo de conceitos. Termina com `/relatorio-ronda [ronda]` disponível a
qualquer momento para ver o progresso desta ronda.
