---
description: Audita um site criado/redesenhado — SEO, AEO, GEO, performance, acessibilidade, factualidade e segurança
argument-hint: "[cliente]"
---

Audita a página do cliente seguindo as skills `seo-aeo-geo` e `redesign-premium`.

## Passos

1. Identifica o cliente por `$ARGUMENTS` e lê `sites/[slug]/[slug].html` (e `entidade.md`, se existir).
2. Avalia e atribui, cada um de 0 a 100, com justificação curta:
   - `seo_score` — checklist SEO da skill `seo-aeo-geo`.
   - `aeo_score` — checklist AEO da skill `seo-aeo-geo`.
   - `geo_score` — checklist GEO da skill `seo-aeo-geo` + completude da ficha de entidade.
   - `performance_score` — ficheiro único, sem bibliotecas pesadas, imagens otimizadas, poucas fontes.
   - `accessibility_score` — contraste, `alt`, labels, hierarquia de headings.
3. Avalia factualidade e segurança (booleanos que determinam o `audit_status`):
   - `factual_review_status`: procura qualquer facto que pareça inventado (serviço/preço/testemunho/prémio/credencial não confirmado na base de dados) e qualquer placeholder apresentado como facto real.
   - `schema_status`: o `Schema.org` usado corresponde só a dados confirmados (nunca `AggregateRating`/testemunhos fabricados).
   - `security_status`: nenhum segredo (chaves, tokens, credenciais) no HTML/JS do frontend; formulário (se existir) não está avariado; a página não está acidentalmente indexável se for uma demo/rascunho.
4. Determina `audit_status`:
   - **`BLOQUEADO`** se houver qualquer um destes: informação inventada, schema falso, testemunhos/avaliações falsas, credenciais não confirmadas, placeholders apresentados como factos, incoerências factuais, conteúdo duplicado em massa entre clientes, segredos no frontend, formulário avariado, demo indexável, ou problema legal grave (ex.: claim de resultado clínico não sustentado).
   - **`AVISO`** se houver problemas menores (ex.: meta description em falta, imagem sem `alt`, score de performance médio) sem risco factual/legal.
   - **`PASSOU`** se tudo o resto estiver dentro dos critérios.

## Saída

Tabela com os 5 scores + `audit_status` + lista de problemas encontrados (um por linha,
com o que corrigir). Se `BLOQUEADO`, é explícito que `/publicar` não deve avançar até
corrigir. Atualiza `prospector.db`: `seo_score`, `aeo_score`, `geo_score`, `audit_status`,
`factual_review_status`, e `status = 'auditoria'` (pipeline) enquanto o site ainda não
tiver sido publicado — `/publicar` continua a mover para `status = 'publicado'` como hoje.

**Regista também na tabela `sites` (Fase 2)** — é aqui, não em `leads`, que
`performance_score` e `accessibility_score` finalmente ficam persistidos (antes da Fase 2
eram calculados mas nunca gravados em lado nenhum): localiza a linha mais recente e não
cancelada para este lead (`SELECT site_id FROM sites WHERE lead_id=? AND status<>'CANCELADO' ORDER BY site_id DESC LIMIT 1`)
e faz `UPDATE sites SET seo_score=?, aeo_score=?, geo_score=?, performance_score=?,
accessibility_score=?, audit_status=?, audit_date=date('now'), status='EM_AUDITORIA',
updated_at=datetime('now','localtime') WHERE site_id=?` (só avança `status` para
`EM_AUDITORIA` se ainda não estiver num estado mais avançado — nunca regredir um site já
`DEMO_PRONTA`/`ENVIADO_AO_CLIENTE`/`PUBLICADO`). Insere também a linha correspondente em
`sites_historico_estado` sempre que o `status` mudar. Se não existir nenhuma linha `sites`
para o lead (uso direto do comando antes de qualquer `/criar-site`/`/redesenhar`), avisa o
utilizador em vez de inventar uma — a auditoria pressupõe que o site já foi gerado.
