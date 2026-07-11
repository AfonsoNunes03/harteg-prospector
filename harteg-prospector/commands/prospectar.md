---
description: Procura no Google Maps negócios sem website ou com website fraco e gera a lista de leads, com classificação e score
argument-hint: "[nicho] [cidade] [--todos|--sem-site|--site-fraco] — padrão: --todos"
---

Prospeta leads seguindo a skill `prospeccao-maps` (que também define a classificação de
cada negócio), pontua-os pela skill `scoring-oportunidade` e verifica duplicados pela
skill `deduplicacao-leads` antes de gravar cada um.

## Preparação

1. Lê `prospector-config.json` na pasta ligada. Se não existir, orienta a correr `/setup` primeiro.
2. Determina nicho e cidade: usa os argumentos `$ARGUMENTS` se indicados; senão, pergunta ao utilizador qual dos nichos padrão do config usar (e confirma a cidade). O utilizador pode SEMPRE trocar nicho e cidade na hora — nunca fiques preso aos padrões.
3. Determina o modo a partir das flags em `$ARGUMENTS`:
   - **`--todos`** (padrão — usa este modo se nenhuma flag for indicada): avalia negócios sem website E com website fraco.
   - **`--sem-site`**: avalia só negócios sem presença web própria (`opportunity_type = SEM_SITE`).
   - **`--site-fraco`**: avalia só negócios com site próprio ativo mas fraco (`opportunity_type = SITE_FRACO`).
4. Lê `leads.md`/`prospector.db` na pasta ligada (se existirem) para saber quais negócios já foram avaliados. A exclusão final de duplicados é sempre confirmada pela skill `deduplicacao-leads` (passo obrigatório antes de gravar, ver secção "Deduplicação" abaixo) — esta leitura inicial é só orientação, não substitui essa verificação.

## Execução

Usa as ferramentas do Claude in Chrome (carrega via ToolSearch se necessário) para abrir o Google Maps e executar o fluxo completo descrito na skill `prospeccao-maps`, adaptado ao modo escolhido:

- Procurar "[nicho] em [cidade]".
- Avaliar até 25 estabelecimentos ou até atingir o número de leads qualificados do config (padrão 10), o que vier primeiro.
- **Negócios sem website NUNCA são descartados automaticamente** (isto muda o comportamento anterior do plugin) — classifica-os como `SEM_SITE` e continua a avaliação normalmente, salvo se o modo for `--site-fraco`.
- Para cada candidato, classifica exatamente um `opportunity_type` seguindo a secção "Classificação" da skill `prospeccao-maps`: `SEM_SITE`, `SITE_FRACO`, `SITE_RAZOAVEL`, `SITE_BOM`, `INATIVO`, `DADOS_INSUFICIENTES`, `DIRETORIO_TERCEIROS` ou `DUPLICADO`.
- Antes de qualificar, confirma o que for possível (regista o que NÃO foi possível confirmar em vez de inventar): negócio ativo, atividade pública nos últimos 3 anos, nota, nº e atualidade das avaliações, telefone, e-mail, WhatsApp (formato `351número`), localização, redes sociais, imagens utilizáveis, identidade visual, serviços verificáveis, e se há sinais de duplicação com um lead já avaliado.
- Regista as fontes de cada facto (`public_sources`, ex.: `["google-maps-perfil", "site-oficial", "instagram"]`) e o nível de confiança global (`data_confidence`: ALTA se 2+ fontes concordantes, MEDIA se 1 fonte fiável, BAIXA se inferido/parcial).
- **Nunca inventar dados ausentes** — campo sem confirmação fica `null`, não um palpite.

## Scoring (obrigatório, por cada lead qualificado — não descartado)

Depois de recolher os sinais de um lead, calcula o score chamando a skill `scoring-oportunidade`:

```bash
python3 "[caminho da skill scoring-oportunidade]/references/scoring.py" '{"opportunity_type": "...", "nota": ..., ...}'
```

Guarda o resultado (`opportunity_score`, `score_breakdown`, `outreach_strategy`,
`outreach_strategy_reason`, `qualification_reason`/`discard_reason`, `human_review_required`)
junto com os restantes campos do lead. O score e a estratégia são uma **recomendação** —
nunca autorizam produção de site (isso é sempre do portão de produção, noutro comando).

## Deduplicação (obrigatório, antes de gravar cada lead)

Antes do upsert em `prospector.db`, verifica sempre o candidato pela skill `deduplicacao-leads`:

```bash
python3 "[caminho da skill deduplicacao-leads]/references/dedup.py" '{"nome": "...", "morada": "...", "concelho": "...", "google_place_id": "...", "dominio": "...", "telefone": "...", "whatsapp": "...", "email": "..."}' --db prospector.db
```

- **`NOVO`** → grava normalmente, continua o fluxo abaixo.
- **`DUPLICADO_EXATO`** → **não crias um lead novo**. Diz ao utilizador "já existia — dados atualizados" (não conta como um lead novo na tabela final).
- **`DUPLICADO_PROVAVEL` / `NECESSITA_REVISAO`** → **não insere nada**; fica em espera na fila de revisão (`leads_revisao_duplicados`, sem UI ainda). Diz ao utilizador quantos candidatos ficaram em espera, mas não os apresentes como leads novos.

Nunca classifiques manualmente como `DUPLICADO` sem correr o script — é o `dedup.py` que decide, não o julgamento do momento.

## Saída — base de dados + Google Sheets + dashboard + cópia local

1. **Base de dados**: upsert em `prospector.db` (skill `dashboard-leads`) com todos os campos recolhidos e calculados: `opportunity_type`, `has_website`, `current_website_url`, `public_sources`, `social_profiles`, `recent_activity`, `data_confidence`, `source_count`, `verified_at` (agora), `opportunity_score`, `score_breakdown`, `qualification_reason`, `discard_reason`, `outreach_strategy`, `outreach_strategy_reason`, `human_review_required`, `concelho`, `distrito`, `morada`, `google_place_id`. Estado inicial: `novo` para qualificados, `descartado` para os eliminados (`DUPLICADO`, `SITE_BOM`, ou dados insuficientes mesmo após tentativa de confirmação). Nichos e localidades novos entram automaticamente nos respetivos catálogos — não é preciso nenhum passo extra.
2. **Google Sheets**: guarda os leads numa FOLHA DE CÁLCULO DO GOOGLE via conector do Google Drive — `create_file` com `contentMimeType: text/csv` e o CSV como `textContent`. Título: `Leads Prospector — [nicho] [cidade]`. Colunas: #, Nome, Tipo, Nota, Avaliações, E-mail, Telefone, Site atual, Score, Estratégia, Motivo, Situação, Estado, URL nova. Inclui TODOS os avaliados (qualificados E descartados), ordenados por score decrescente. Devolve o link da folha ao utilizador.
3. **Cópia local**: mantém `leads.md` na pasta ligada como cópia de trabalho, com as mesmas colunas. Em rondas novas, soma os leads novos aos antigos numa única folha, nunca dupliques um negócio já avaliado (classifica como `DUPLICADO` e descarta).
4. **Dashboard**: cria/atualiza `dashboard.html` na raiz da pasta ligada seguindo a skill `dashboard-leads`.

A entrega final DEVE incluir a confirmação explícita "Dashboard atualizado: [N] leads" (criando o dashboard pela skill `dashboard-leads` se a pasta não tiver um — obrigatório, nunca saltes este passo). Mostra a tabela ao utilizador (nome, tipo, score, estratégia recomendada) com o link da folha e do `dashboard.html`, e sugere o próximo passo: `/selecionar-ronda` para montar a próxima ronda comercial.
