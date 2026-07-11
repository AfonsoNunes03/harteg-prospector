---
description: Cria um site de raiz para um lead SEM_SITE, após aprovação (bloqueado pelo portão de produção)
argument-hint: "[cliente] [--sem-crm|--crm] [--sem-chatbot|--chatbot-faq|--chatbot-ia]"
---

Cria o site de raiz de um lead `SEM_SITE`, seguindo a skill `redesign-premium` (padrão
estético e estrutural) e a skill `seo-aeo-geo` (requisitos de SEO/AEO/GEO). Ao contrário
do `/redesenhar`, não há site antigo para extrair conteúdo — os factos vêm de fontes
públicas confirmadas e/ou de informação fornecida diretamente pelo cliente.

## Portão de produção (BLOQUEANTE — primeiro passo, sempre)

```bash
python3 "[caminho da skill portao-producao]/references/portao_producao.py" --db prospector.db --slug [slug]
```

Se `autorizado: false`, PARA imediatamente e mostra:

```
PRODUÇÃO BLOQUEADA — [motivo devolvido pelo script]
```

com a recomendação (`/preparar-chamada [cliente]` ou `/criar-conceito [cliente]`). Nunca
criar HTML de produção sem `autorizado: true`.

## Configuração de features (placeholders técnicos desta fase)

Lê as flags de `$ARGUMENTS` e guarda em `prospector.db` (sem implementar backend real
nesta fase — ver `docs/arquitetura-crm-chatbot-futura.md`):

- `--sem-crm` (padrão) / `--crm` → `crm_enabled` (0/1). Com `--crm`: marca `crm_enabled=1`
  mas `product_plan` regista "CRM planeado" — não gerar backend agora.
- `--sem-chatbot` (padrão) / `--chatbot-faq` / `--chatbot-ia` → `chatbot_mode`
  (`desativado`/`faq`/`ia`). Com qualquer um dos dois últimos: `chatbot_mode` fica gravado
  mas **não implementar nenhum chatbot real** nesta fase — o site sai sem chatbot funcional,
  só com o modo planeado registado.
- `form_enabled`, `analytics_enabled`, `utm_enabled`: não ativar por defeito nesta fase
  (fica `0`) — preparação estrutural apenas.
- O botão de WhatsApp é sempre incluído (não é uma feature opcional, é o CTA principal).

## Recolha de conteúdo (sem inventar nada)

1. Reúne o que já está confirmado em `prospector.db`: nome, nicho, cidade, telefone,
   WhatsApp, e-mail, redes sociais, `public_sources`, nota/avaliações do Google.
2. Se o utilizador tiver mais informação do cliente (recolhida na chamada ou em conversa
   direta — serviços, morada exata, horários), usa-a; caso contrário, **nunca inventar**:
   serviços, preços, horários, equipa, credenciais, testemunhos, avaliações, prémios,
   experiência, morada, resultados, promoções, disponibilidade.
3. Qualquer dado não confirmado fica com placeholder explícito no HTML (ex.: `[a confirmar
   com o cliente: horário de funcionamento]`), listado à parte no fim da entrega, e
   **bloqueia a publicação** até ser confirmado (`/publicar` não deve correr enquanto
   houver placeholders por preencher).

## Construção

Aplica a skill `redesign-premium` (estrutura, copywriting, responsividade, checklist) e a
skill `seo-aeo-geo` (title/meta/schema/FAQ/ficha de entidade GEO) integralmente, adaptando
apenas o facto de não existir "antes" — é a primeira versão, não uma recriação. Gera
`sites/[slug]/[slug].html` + `[slug]-editor.html`, e cria a ficha de entidade GEO em
`sites/[slug]/entidade.md`.

## Saída

Lista de placeholders pendentes (se houver) — bloqueantes para publicação — e os
ficheiros gerados. Atualiza `prospector.db`: `status`, `crm_enabled`, `chatbot_mode`,
`form_enabled`, `analytics_enabled`, `utm_enabled`, `production_level`.

**Regista a conclusão na tabela `sites` (Fase 2)**, no mesmo espírito do upsert acima
(`python3 - <<EOF ... sqlite3 ... EOF`):
1. Procura `SELECT site_id FROM sites WHERE lead_id=? AND site_origin IN ('NEW_SITE','CONCEPT') AND status='PENDING_GERACAO'`.
2. Se encontrares → `UPDATE sites SET status='GERADO', current_site_path=?, editor_path=?, updated_at=datetime('now','localtime') WHERE site_id=?` e insere uma linha em `sites_historico_estado` (`estado_anterior='PENDING_GERACAO'`, `estado_novo='GERADO'`, `nota='gerado via /criar-site'`).
3. Se não encontrares (uso direto do comando sem ter passado pelo botão "Gerar site" do dashboard) → `INSERT INTO sites(lead_id, client_name, niche, city, municipality, district, site_origin, status, current_site_path, editor_path, request_command) VALUES (?,?,?,?,?,?,'NEW_SITE','GERADO',?,?,?)` com os dados do lead, e insere uma linha de histórico com `estado_anterior=NULL`, `estado_novo='GERADO'`, `nota='gerado via /criar-site (sem pedido prévio no dashboard)'`.

Sugere `/auditar-site [cliente]` antes de `/publicar`.
