---
description: Regista a aprovação humana explícita de uma demo candidata (DEMO_FIRST), desbloqueando a produção completa
argument-hint: "[cliente]"
---

Regista a aprovação de uma demo — a estratégia `DEMO_FIRST` recomendada pelo score
**nunca** autoriza produção sozinha; este comando é o único caminho para uma demo
avançar para produção completa.

## Passos

1. Identifica o cliente por `$ARGUMENTS`. Confirma que `outreach_strategy = 'DEMO_FIRST'` (ou que o utilizador está a fazer um override explícito e consciente — regista `human_override` com motivo, se for esse o caso).
2. Mostra ao utilizador o `score_breakdown`, o `qualification_reason` e os dados-chave do lead (nota, avaliações, dados de confiança) para uma decisão informada.
3. Pergunta explicitamente: **"Aprovas a produção de uma demo completa para este cliente? (sim/não)"** — nunca inferir de pedidos anteriores.
4. Conforme a resposta:
   - **Aprovado**: `prospector.db` — `demo_approved = 1`, `human_approved = 1`, `demo_reason` (o motivo dado pelo utilizador, se houver).
   - **Rejeitado**: `demo_approved = 0`, sugere `/preparar-chamada` ou `/criar-conceito` como alternativa mais barata.
5. Atualiza o `dashboard.html` (skill `dashboard-leads`).

## Saída

Confirma o novo estado. Se aprovado, informa que o portão de produção (skill
`portao-producao`) já permite avançar com `/criar-site [cliente]` ou `/redesenhar [cliente]`.
