---
name: scoring-oportunidade
description: Esta skill deve ser usada para classificar e pontuar leads prospetados (SEM_SITE, SITE_FRACO, etc.) e recomendar a estratégia comercial (CALL_FIRST, CONCEITO_FIRST, DEMO_FIRST, HUMAN_REVIEW). Aciona sempre que /prospectar qualificar um novo lead, ou quando /selecionar-ronda, /preparar-chamada ou /criar-conceito precisarem do score/estratégia de um lead já guardado.
---

# Scoring de oportunidade e estratégia comercial

O score nunca é "sentido" pelo modelo — é sempre calculado por `references/scoring.py`
(determinístico, sem dependências), para que o mesmo lead com os mesmos sinais produza
sempre o mesmo resultado. **O score recomenda uma estratégia; nunca autoriza produção**
(isso é sempre da skill `portao-producao`).

## Classificação (`opportunity_type`)

Atribuir exatamente um destes valores por lead, com base no que foi confirmado:

- **SEM_SITE** — sem domínio próprio identificável; só há Google Business Profile, Instagram/Facebook, ou diretório de terceiros.
- **SITE_FRACO** — site próprio ativo mas com 2+ problemas objetivos (ver skill `prospeccao-maps`).
- **SITE_RAZOAVEL** — site próprio ativo, funcional, mas sem ser um caso claro de oportunidade nem de excelência.
- **SITE_BOM** — site próprio já profissional — descartar, sem oportunidade objetiva.
- **INATIVO** — negócio sem sinais de atividade recente (ver critérios abaixo).
- **DADOS_INSUFICIENTES** — não foi possível confirmar dados mínimos com confiança.
- **DIRETORIO_TERCEIROS** — presença apenas num diretório/linktree que não é site próprio.
- **DUPLICADO** — já avaliado numa prospeção anterior (mesmo negócio).

Nunca inventar dados ausentes. Cada facto usado no score deve ter fonte registada
(`public_sources`) e nível de confiança (`data_confidence`: ALTA/MEDIA/BAIXA).

## Calcular o score (sempre via script, nunca "a olho")

```bash
python3 references/scoring.py '{
  "opportunity_type": "SEM_SITE",
  "negocio_ativo": true, "atividade_recente_3anos": true,
  "nota": 4.8, "avaliacoes": 62, "avaliacoes_recentes": true,
  "tem_telefone": true, "tem_whatsapp": true, "tem_email": false,
  "redes_sociais_ativas": true, "imagens_utilizaveis": true,
  "identidade_visual_utilizavel": true, "servicos_verificaveis": true,
  "valor_potencial": "ALTO", "acesso_decisor_provavel": true,
  "source_count": 2, "data_confidence": "ALTA"
}'
```

Devolve `opportunity_score` (0-100), `score_breakdown` (lista de fatores com pontos e motivo —
guardar tal e qual para o dashboard/painel lateral do cliente), `outreach_strategy`,
`outreach_strategy_reason`, `human_review_required`, `qualification_reason`/`discard_reason`.

## Limiares de estratégia (ver o script para a lógica exata)

| Score | Estratégia |
|---|---|
| < 60, ou dados de confiança BAIXA/contraditórios | `HUMAN_REVIEW` |
| 60–74 | `CALL_FIRST` |
| 75–87 | `CALL_FIRST` (ou `CONCEITO_FIRST` se houver imagens + identidade visual + confiança ALTA) |
| ≥ 88 | `DEMO_FIRST` — candidato, **sempre `human_review_required=true`** |

`SITE_BOM` e `DUPLICADO` são descartados automaticamente (`discard_reason` preenchido,
sem estratégia). Os pesos estão documentados e são configuráveis no topo de `scoring.py`
(`PESOS_POSITIVOS`/`PESOS_NEGATIVOS`) — qualquer ajuste fica registado ali, nunca disperso.

## Guardar na base de dados

Depois de calcular, gravar no `prospector.db` (via upsert, como os restantes comandos):
`opportunity_type`, `has_website`, `current_website_url`, `public_sources` (JSON),
`social_profiles` (JSON), `recent_activity`, `opportunity_score`, `score_breakdown` (JSON),
`data_confidence`, `qualification_reason`, `discard_reason`, `verified_at` (agora),
`source_count`, `estimated_work_minutes`, `estimated_token_cost`, `outreach_strategy`,
`outreach_strategy_reason`, `human_review_required`.
