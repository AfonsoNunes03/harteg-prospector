---
name: dashboard-leads
description: Esta skill deve ser usada para criar e ATUALIZAR o dashboard de leads — o painel de controlo local (SQLite + página web) onde o utilizador gere prospeções, sites, publicações e propostas. Aciona sempre que qualquer comando do plugin mudar dados de leads (/prospectar, /redesenhar, /publicar, /proposta), ou quando o utilizador disser "dashboard", "painel", "os meus leads", "controlo de clientes", "base de dados de leads".
---

# Dashboard de leads (SQLite + página local)

Arquitetura na RAIZ da pasta ligada:

- **`prospector.db`** — base de dados SQLite, a FONTE DA VERDADE dos leads.
- **`dashboard-server.py` + `iniciar-dashboard.bat`** — mini-servidor local (Python padrão, sem dependências). O utilizador dá duplo clique no .bat → abre `http://localhost:8765` com o painel completo: editar, eliminar e arrastar cartões guarda diretamente na base de dados.
- **`dashboard.html`** — a página do painel (gerada do template). Servida pelo servidor (modo base de dados) ou aberta por duplo clique (modo ficheiro: só leitura + edições presas ao browser). O emblema no topo indica o modo.

## Setup (uma vez, no /setup ou na primeira utilização)

1. Copia `references/dashboard-server.py` e `references/iniciar-dashboard.bat` desta skill para a raiz da pasta ligada.
2. Cria o `prospector.db` com o esquema abaixo (via python3/sqlite3 no bash).
3. Gera o `dashboard.html` a partir de `references/dashboard-template.html` substituindo `__DADOS__` pelo snapshot JSON.
4. Diz ao utilizador: "duplo clique em `iniciar-dashboard.bat` abre o painel com a base de dados ligada" (requer Python instalado no Windows — se não tiver, o dashboard.html funciona em modo ficheiro).

## Esquema da base de dados

```sql
CREATE TABLE IF NOT EXISTS leads(
  slug TEXT PRIMARY KEY, nome TEXT, nicho TEXT, cidade TEXT, nota REAL, avaliacoes INTEGER,
  email TEXT, telefone TEXT, whatsapp TEXT, siteAntigo TEXT, motivo TEXT,
  status TEXT DEFAULT 'novo', urlNova TEXT, dataProposta TEXT, valor REAL, obs TEXT,
  contratoStatus TEXT DEFAULT 'pendente', contratoEm TEXT, manutencao REAL, pago INTEGER DEFAULT 0,
  docCliente TEXT, endCliente TEXT,
  atualizado TEXT DEFAULT (datetime('now','localtime')));
```

Estados: `novo | redesenhado | publicado | proposta | respondeu | fechado | descartado`. `slug` é a chave.

### Schema v2 — MVP Comercial 1 (prospeção/scoring/rondas/conceito/produção)

A partir da v2, `conexao()` em `dashboard-server.py` acrescenta (via `ALTER TABLE ADD COLUMN`
idempotente, com backup automático do `.db` antes da 1ª alteração) as colunas de
`COLUNAS_MVP1`: classificação (`opportunity_type`, `has_website`, `current_website_url`,
`public_sources`, `social_profiles`, `recent_activity`), scoring (`opportunity_score`,
`score_breakdown`, `data_confidence`, `qualification_reason`, `discard_reason`, `verified_at`,
`source_count`, `estimated_work_minutes`, `estimated_token_cost`), estratégia
(`outreach_strategy`, `outreach_strategy_reason`, `production_level`), rondas (`batch_id`,
`batch_priority`), chamadas (`decision_maker`, `call_status`, `call_attempts`, `last_call_at`,
`last_contact_at`, `next_contact_at`, `interest_status`, `call_notes`,
`preferred_contact_channel`), conceito/demo (`concept_status`, `concept_path`,
`concept_approved`, `demo_requested`, `demo_approved`, `demo_reason`), features do site
(`crm_enabled`, `chatbot_mode`, `form_enabled`, `analytics_enabled`, `utm_enabled`), auditoria
(`seo_score`, `aeo_score`, `geo_score`, `audit_status`, `factual_review_status`), aprovação
(`human_approved`, `human_override`, `publication_consent`), comercial (`product_plan`,
`setup_value`, `monthly_value`, `technical_alerts`) e `created_at` (o `atualizado` já
existente cumpre o papel de `updated_at`).

A tabela `schema_info(versao)` guarda a versão aplicada. **Rollback**: repor o `.bak-AAAAMMDDHHMMSS`
gerado automaticamente antes da migração restaura o schema anterior sem perdas. O `opportunity_score`
e a `outreach_strategy` **nunca autorizam produção sozinhos** — ver a skill `portao-producao`.

### Schema v3 — Fase 1 Fundação (multinicho + multilocalidade Tomar-Coimbra)

`COLUNAS_FASE1` acrescenta (mesmo mecanismo idempotente, mesmo backup automático):
`concelho`, `distrito` (nullable — leads antigos ficam `NULL`, o resto do sistema usa
sempre `COALESCE(concelho, cidade)`), `morada`, `google_place_id` (único a nível de BD,
`idx_leads_place_id`), campos normalizados para deduplicação (`dominio_normalizado`,
`telefone_normalizado`, `whatsapp_normalizado`, `email_normalizado`, `nome_normalizado`),
`last_seen_at`, `fontes_deteccao` (JSON), e o resultado da deduplicação
(`dedup_status`, `dedup_match_slug`, `dedup_match_motivo`, `dedup_reviewed`).

Duas tabelas novas: **`sites`** (site_id, lead_id, client_name, niche, city, municipality,
district, site_origin `NEW_SITE|REDESIGN|CONCEPT`, caminhos original/atual/preview/editor/
comparação, status, auditoria SEO/AEO/GEO/factualidade — ainda sem UI própria na Fase 1,
mas já pronta para a Fase 2 ligar "Gerar site"/"Redesenhar site" do Kanban; um índice único
parcial em `(lead_id, site_origin) WHERE status='PENDING_GERACAO'` impede pedidos duplicados)
e **`leads_revisao_duplicados`** (fila de duplicados prováveis/a rever, sem UI ainda).

**Catálogos de nicho/localidade** (`references/nichos-catalogo.json`,
`references/localidades-catalogo.json` — versionados e curados; os `.local.json`
homónimos são gitignored e só recebem descobertas automáticas do scraping, nunca
escritas manuais). Servidos via `GET /api/nichos` e `GET /api/localidades` (catálogo +
contagem real de leads, já ordenados). Novo nicho/localidade num lead gravado por
`POST /api/leads` é acrescentado automaticamente ao `.local.json` — nunca é preciso
editar o catálogo à mão nem mudar código.

**Deduplicação**: `POST /api/leads` corre a skill `deduplicacao-leads` como rede de
segurança antes de inserir um slug novo (a verificação principal é feita pelo LLM em
`/prospectar`, ver skill `prospeccao-maps`) — `DUPLICADO_EXATO` funde no lead existente
em vez de criar um novo; `DUPLICADO_PROVAVEL`/`NECESSITA_REVISAO` vão para
`leads_revisao_duplicados` em vez de criar um lead.

### Schema v4 — Fase 2 (geração de sites via Kanban, autorização, responsividade)

`COLUNAS_FASE2_LEADS` acrescenta a `leads`: `production_approved`, `approval_source`
(`CALL` quando vem de `/registar-chamada` com `CLIENTE_AUTORIZOU_SITE`; `MANUAL` quando
vem do modal "Autorizar produção" do dashboard), `approval_date`, `approval_notes`,
`approved_by`. `COLUNAS_FASE2_SITES` acrescenta a `sites`: `accessibility_score`,
`performance_score`, `audit_date` (os dois primeiros já eram calculados por
`/auditar-site` mas nunca tinham onde ficar gravados antes desta fase), os campos de
validação responsiva manual (`desktop_validated`, `tablet_validated`, `mobile_validated`,
`responsive_status` `PENDING|FAILED|NEEDS_FIX|PASSED`, `responsive_notes`,
`responsive_validated_at`, `desktop_notes`, `tablet_notes`, `mobile_notes` — sem
ferramenta automática de QA, é um checklist humano, ver `docs/teste-manual-fase2-responsivo.md`),
`request_command` (o `/criar-site slug` ou `/redesenhar slug` exato mostrado/copiado no
dashboard) e `noindex_confirmed`. Nova tabela **`sites_historico_estado`** (site_id,
estado_anterior, estado_novo, criado_em, nota) — uma linha por transição de `sites.status`,
nunca apagada.

**`portao_producao.py` ganha um ramo novo**: `production_approved` autoriza tal como
`demo_approved`/`concept_approved`/etc. já autorizavam — nunca reimplementado em JS.
`dashboard-server.py` importa o módulo (mesmo padrão defensivo do import de `dedup.py`) e
usa-o em dois sítios: `GET /api/leads` devolve um campo calculado `producao_autorizada`
por lead (só um sinal para o Kanban decidir o estado do botão — nunca a decisão real), e
`POST /api/sites/pedido` reconfirma a autorização, autoritativamente, antes de criar
qualquer pedido.

**Vocabulário de `sites.status`** (sem `CHECK`, livre para o dashboard escrever qualquer
um): `PENDING_GERACAO`, `EM_GERACAO`, `GERADO`, `FALHOU`, `CANCELADO`, `EM_EDICAO`,
`EM_AUDITORIA`, `RESPONSIVIDADE_PENDENTE`, `RESPONSIVIDADE_FALHOU`, `DEMO_PRONTA`,
`ENVIADO_AO_CLIENTE`, `APROVADO_PELO_CLIENTE`, `PUBLICADO`.

**Endpoints novos**: `GET /api/sites` (todas as linhas), `POST /api/sites/pedido`
(`{lead_id, site_origin}` → valida dados mínimos, portão, ausência de pedido/site
duplicado para o mesmo par lead+origem — usa `criar_pedido_site()`, sempre HTTP 200 com
`{ok:false, motivo, recomendacao}` em caso de bloqueio, nunca um código de erro), `PUT
/api/sites/<site_id>` (atualização genérica, regista histórico sempre que `status` muda).
**O servidor Python nunca invoca o Claude Code** — só cria/gere o pedido; o comando exato
(`request_command`) é mostrado para o utilizador copiar e correr manualmente. `/criar-site`
e `/redesenhar` fecham o ciclo, atualizando a linha `sites` para `GERADO` no fim (ver os
próprios comandos).

**Kanban**: botão "Gerar site"/"Redesenhar site" (visível em `SEM_SITE`/`SITE_FRACO`) fica
desativado com tooltip — e abre um modal explicativo ao clicar, para toque/acessibilidade —
enquanto `producao_autorizada` for falso; depois de um pedido existir, o mesmo lugar passa
a "Abrir pedido"/"Abrir site", nunca permitindo um segundo pedido para o mesmo par
lead+origem (o índice único parcial `idx_sites_lead_origin_pending` é a rede de segurança
final a nível de BD).

**Página Sites**: fusão, só de leitura, de linhas reais de `sites` com uma projeção de
leads antigos que têm `status` de site mas ainda não têm linha em `sites` (compatibilidade
com dados anteriores à Fase 2 — nunca escreve nada a partir dessa projeção).

## Como os comandos atualizam (SEMPRE os 2 passos)

1. **Upsert na base de dados** via bash (exemplo):
```bash
python3 - <<'EOF'
import sqlite3
c = sqlite3.connect('CAMINHO/prospector.db')
c.execute("INSERT INTO leads (slug,nome,status,...) VALUES (?,?,?,...) ON CONFLICT(slug) DO UPDATE SET status=excluded.status, atualizado=datetime('now','localtime')", (...))
c.commit()
EOF
```
   - `/prospectar` → insere leads (`novo`) e descartados (`descartado`, motivo em `obs`). NUNCA sobrescreva um lead cujo estado já avançou.
   - `/redesenhar` → `status='redesenhado'` · `/publicar` → `status='publicado'`, `urlNova` · `/proposta` → `status='proposta'`, `dataProposta`.
   - Utilizador conta que respondeu/fechou negócio → `status='respondeu'|'fechado'`, `valor` (+ `manutencao` se houver mensalidade).
   - `/contrato` → `contratoStatus='enviado'` + `contratoEm`. Cliente assinou → `contratoStatus='assinado'`. Pagamento recebido → `pago=1`.
2. **Regenerar o snapshot**: lê todos os leads da base de dados e regrava `dashboard.html` do template com o JSON incorporado atualizado (`{"atualizado": "...", "leads": [...]}`) — é o fallback para quem abre sem servidor.

Se a base de dados não existir ainda (utilizador antigo), cria-a e importa os leads do snapshot incorporado no `dashboard.html` atual antes do upsert. Respeita edições do utilizador: antes de regravar um lead, lê o registo atual da base de dados.

## O que o painel faz sozinho (não reimplementar)

Kanban drag & drop, edição em modal, eliminação, pesquisa, paginação automática, funil, follow-ups (proposta 4+ dias), receita fechada/potencial, vista Contratos (estado pendente/enviado/assinado + link do documento + pago) e vista Financeiro (recebido, a receber, MRR de manutenções, projeção a 12 meses) — tudo no template. O plugin só mantém a BASE DE DADOS correta e o snapshot atualizado.
