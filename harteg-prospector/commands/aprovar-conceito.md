---
description: Regista a aprovação (ou rejeição) humana de um conceito rápido, desbloqueando a produção
argument-hint: "[cliente]"
---

Regista a decisão humana sobre o conceito de um cliente — este é um dos passos que
satisfaz o portão de produção (skill `portao-producao`).

## Passos

1. Identifica o cliente por `$ARGUMENTS`. Se não tiver `concept_path` preenchido, avisa que ainda não existe conceito criado (`/criar-conceito [cliente]` primeiro) e para.
2. Mostra o resumo do conceito (diagnóstico + link do mockup) e pergunta explicitamente: **"Aprovas este conceito para avançar para produção? (sim/não)"** — nunca inferir a aprovação de um pedido anterior ou de contexto ambíguo.
3. Conforme a resposta:
   - **Aprovado**: atualiza `prospector.db` — `concept_status = 'aprovado'`, `concept_approved = 1`, `status = 'conceito'` (ou o estado seguinte do pipeline aplicável).
   - **Rejeitado**: `concept_status = 'rejeitado'`, `concept_approved = 0`. Pergunta se quer registar o motivo (`call_notes`) e sugerir `/preparar-chamada` de novo ou descartar.
4. Atualiza o `dashboard.html` (skill `dashboard-leads`).

## Saída

Confirma o novo estado. Se aprovado, informa que o portão de produção já permite avançar
com `/criar-site [cliente]` ou `/redesenhar [cliente]`.
