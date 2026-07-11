---
description: Gera o briefing de cold call para um lead — factual, pronto a usar, em português de Portugal
argument-hint: "[cliente]"
---

Prepara o briefing de chamada para o lead indicado, seguindo a skill `cold-call`.

## Passos

1. Identifica o cliente por `$ARGUMENTS` ou, se vazio, lista os leads com `call_status = NAO_CONTACTADO` ordenados por `opportunity_score` e pergunta qual.
2. Lê o registo completo do lead em `prospector.db`: nome, nicho, cidade, `opportunity_type`, `current_website_url`, nota/avaliações, `public_sources`, `motivo`, `score_breakdown`, `outreach_strategy`, `decision_maker` (se já confirmado), `call_notes` de tentativas anteriores.
3. Gera o briefing seguindo EXATAMENTE a estrutura da skill `cold-call` — só com factos que já estão na base de dados ou nas fontes registadas. **Nunca inventar**: nome do decisor (só usar se `decision_maker` estiver preenchido — senão orienta a perguntar "falo com o responsável?"), horários, preços, disponibilidade, histórico de conversas anteriores que não existiram.
4. Apresenta o briefing completo no chat, pronto a usar durante a chamada.

## Saída

Mostra o briefing e lembra: depois da chamada, corre `/registar-chamada [cliente]` para guardar o resultado — sem isso a ronda fica incompleta e o lead não avança no funil.
