---
name: rondas-comerciais
description: Esta skill deve ser usada para montar e reportar rondas comerciais — lotes de leads separados entre cold calls, conceitos rápidos e demos candidatas, sempre com produção sujeita a aprovação humana. Aciona quando o utilizador disser "ronda", "lote de leads", "próxima ronda" ou correr /selecionar-ronda ou /relatorio-ronda.
---

# Rondas comerciais

Uma ronda é um lote de trabalho com limites explícitos, para nunca produzir mais do que
o razoável de uma vez e para separar claramente o que é conversa (chamadas) do que é
produção (conceitos, demos).

## Configuração inicial (padrões — ajustáveis em `prospector-config.json`)

- **Periodicidade de referência**: 2 dias (informativo — não há agendamento automático nesta fase).
- **Máximo de demos completas por ronda**: 5.
- **Máximo de conceitos rápidos por ronda**: 10.
- **Estratégia padrão**: `CALL_FIRST`.
- **Produção sempre sujeita a aprovação humana** — os máximos são tetos, nunca metas obrigatórias a preencher a qualquer custo.

## Grupos de uma ronda

1. **Cold calls** — leads `CALL_FIRST`. Sem limite de teto (é conversa, não produção).
2. **Conceitos rápidos** — leads `CONCEITO_FIRST`, até ao máximo configurado.
3. **Demos candidatas** — leads `DEMO_FIRST`, até ao máximo configurado, **sempre** com `human_review_required = true` — nunca avançam para produção sem `/aprovar-demo`.
4. **Revisão humana** — leads `HUMAN_REVIEW` ou com sinais de risco (`human_review_required = true`, dados de confiança BAIXA, contraditórios) — o utilizador decide manualmente o que fazer.
5. **Descartados** — `discard_reason` preenchido (site já bom, duplicado) — não entram no trabalho da ronda, só ficam no relatório para rastreabilidade.

## `/relatorio-ronda [ronda]`

Lê todos os leads com o `batch_id` indicado (ou a ronda mais recente, se omitido) e reporta:
quantos de cada grupo, quantos avançaram (chamada feita, conceito criado, demo aprovada),
quantos ainda pendentes, e os próximos passos sugeridos por lead pendente. Não recalcula
nem altera scores — é só leitura e relatório.
