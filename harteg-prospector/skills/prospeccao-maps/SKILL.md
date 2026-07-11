---
name: prospeccao-maps
description: Esta skill deve ser usada ao prospetar clientes no Google Maps — procurar negócios sem website ou com website fraco, classificar e qualificar leads, avaliar a qualidade de sites de terceiros e montar a folha de leads. Aciona quando o utilizador disser "prospetar", "procurar clientes", "encontrar leads", "clientes sem site", "clientes com site fraco" ou correr /prospectar.
---

# Prospeção no Google Maps

Encontrar o cliente ouro: negócio que JÁ fatura bem (nota alta, muitas avaliações) mas
perde clientes por não ter site, ou por ter um site fraco. Não se cria procura —
corrige-se onde o dinheiro está a escapar. **Negócios sem website são leads válidos —
nunca descartar automaticamente por não terem site.**

## Fluxo (via Claude in Chrome)

1. Abrir `https://www.google.com/maps` e procurar `[nicho] em [cidade]`.
2. Percorrer os resultados um a um, por ordem. Para cada estabelecimento:
   - Abrir o perfil e ler a nota, o nº de avaliações e o link do site.
   - **Filtro 1 — potencial financeiro**: nota ≥ 4.7 E avaliações ≥ 40 é o perfil ideal, mas não é eliminatório sozinho — regista sempre a nota/avaliações reais e deixa o scoring (skill `scoring-oportunidade`) ponderar. Só descarta aqui se não houver NENHUM sinal de negócio ativo e faturável.
   - **Classifica o `opportunity_type`** (ver tabela abaixo) — nunca avances sem uma classificação.
   - **Se `--site-fraco` foi pedido explicitamente**: descarta candidatos `SEM_SITE` (regista o motivo) — o utilizador só quer sites fracos nesta ronda.
   - **Se `--sem-site` foi pedido explicitamente**: descarta candidatos com site próprio ativo — o utilizador só quer SEM_SITE nesta ronda.
   - Site próprio ativo → abrir numa nova aba e avaliar pelos critérios de "site fraco" abaixo para decidir entre `SITE_FRACO`, `SITE_RAZOAVEL` ou `SITE_BOM`.
3. Parar ao atingir a meta de leads qualificados (config, padrão 10) ou após avaliar 25 estabelecimentos.
4. **Antes de gravar cada candidato, verificar sempre por `dedup.py` (skill `deduplicacao-leads`)** — nunca confiar só na memória de resultados já vistos nesta sessão nem em "parece que já vi este". Ver a skill `deduplicacao-leads` para o comando exato e o que fazer com cada resultado (`NOVO` grava; `DUPLICADO_EXATO` atualiza o lead existente sem criar um novo; `DUPLICADO_PROVAVEL`/`NECESSITA_REVISAO` fica em espera para revisão humana, não se grava).

## Classificação (`opportunity_type` — escolher exatamente um)

| Tipo | Quando atribuir |
|---|---|
| `SEM_SITE` | Não existe domínio próprio identificável; só há Google Business Profile, Instagram/Facebook, ou nada. |
| `SITE_FRACO` | Site próprio ativo com 2+ problemas objetivos (ver lista abaixo). |
| `SITE_RAZOAVEL` | Site próprio ativo e funcional, sem ser um caso claro de oportunidade nem de excelência — regista mas normalmente não avança sem pedido explícito. |
| `SITE_BOM` | Site próprio já profissional — descartar, sem oportunidade objetiva. |
| `INATIVO` | Sem sinais de atividade pública nos últimos 3 anos (perfil sem posts/avaliações recentes, telefone desligado, morada fechada). |
| `DADOS_INSUFICIENTES` | Não foi possível confirmar dados mínimos (nome, algum contacto, alguma prova de atividade) mesmo depois de tentar. |
| `DIRETORIO_TERCEIROS` | A única "presença web" é um diretório/linktree/marketplace de terceiros — não conta como site próprio. |
| `DUPLICADO` | O mesmo negócio já foi avaliado numa prospeção anterior. |

Antes de qualificar, confirma o que for possível e regista a fonte de cada facto
(`public_sources`) e o nível de confiança (`data_confidence`: ALTA com 2+ fontes
concordantes, MEDIA com 1 fonte fiável, BAIXA se inferido): negócio ativo, atividade
pública nos últimos 3 anos, nota, nº e atualidade das avaliações, telefone, e-mail,
WhatsApp, localização, redes sociais, imagens utilizáveis, identidade visual, serviços
verificáveis. **Nunca inventar um dado que não conseguiste confirmar — fica `null`.**

## Critérios de site fraco (guardar o motivo específico)

Qualifica como lead se o site (ativo) tiver 2 ou mais destes problemas:

- Layout datado (aparência de template de 10+ anos, tipos de letra de sistema, imagens esticadas/pixeladas)
- Sem CTA claro de marcação/contacto (nenhum botão de WhatsApp ou marcação visível na primeira dobra)
- Domínio gratuito ou alojado em plataforma alheia (Google Sites, Wix grátis, subdomínio de terceiros com marca da plataforma)
- Não responsivo (quebra no telemóvel)
- Conteúdo desorganizado: serviços escondidos, sem hierarquia, texto corrido sem secções
- Sem prova social (nenhuma avaliação/testemunho, apesar da nota alta no Google)

O motivo anotado deve ser objetivo e verificável — vai ser citado na proposta. Ex.: "domínio redireciona para Google Sites gratuito, template básico, sem CTA de marcação".

## Recolha por lead

Nome, nicho, cidade, `concelho`, `distrito` (terminologia portuguesa — nunca "estado"),
`morada` (endereço completo tal como aparece no perfil do Maps — alimenta a regra
6 da deduplicação, nome+morada), `google_place_id` (do URL/dados do perfil do Maps —
o identificador mais forte para deduplicação, recolhe sempre que disponível),
`opportunity_type`, nota, nº de avaliações, atualidade das avaliações, telefone,
WhatsApp, e-mail, URL do site atual (se existir), redes sociais, motivo objetivo
(porque é `SEM_SITE`/`SITE_FRACO`/etc.), `public_sources`, `data_confidence`.

Quando `concelho` não for óbvio a partir do endereço, confirma-o (não presumas que
`cidade` e `concelho` são sempre iguais — ex.: uma localidade pode pertencer a um
concelho com nome diferente). Se o negócio estiver fora das localidades já
conhecidas (corredor Tomar-Coimbra + zona alargada), regista o nome tal como
aparece — é acrescentado automaticamente ao catálogo de localidades, não é preciso
pedir autorização nem alterar código.

**WHATSAPP: recolhe SEMPRE, separado do telefone.** Fontes, por ordem: botão/link de WhatsApp no site do lead (procura `wa.me/`, `api.whatsapp.com` ou ícone de WhatsApp — extrai o número do link); número de telemóvel do perfil do Maps. Regista no formato internacional `351 + número` (ex.: `351912345678`), pronto para `wa.me`. O WhatsApp alimenta os botões do dashboard e é o principal canal de abordagem para leads `SEM_SITE` (estratégia padrão é `CALL_FIRST`, não e-mail).

**CONTACTO É OBRIGATÓRIO, mas não tem de ser e-mail.** A estratégia comercial padrão (`CALL_FIRST`) usa telefone/WhatsApp — o e-mail já não é a única via. Procura telefone, WhatsApp e e-mail por esta ordem de fontes: perfil do Google Maps, site (se existir: rodapé e página de contacto, links `mailto:`), Instagram/Facebook (telefone/WhatsApp em destaque, biografia), pesquisa no Google por "[nome] + contacto". Regista `tem_telefone`/`tem_whatsapp`/`tem_email` como estão confirmados — o scoring (skill `scoring-oportunidade`) já penaliza a ausência total de contacto. Só classifica como `DADOS_INSUFICIENTES` (e descarta) se NÃO encontrares absolutamente nenhum contacto direto após tentar todas as fontes.

## Saída — base de dados + Google Sheets + leads.md local

A base de dados (`prospector.db`, skill `dashboard-leads`) é a fonte da verdade — ver ali o
esquema completo. A folha do Google e o `leads.md` são cópias de leitura/trabalho:

Destino principal: FOLHA DE CÁLCULO DO GOOGLE (via conector do Google Drive: `create_file` com CSV em `textContent` e `contentMimeType: text/csv` — converte automaticamente para Sheets). Título `Leads Prospector — [nicho] [cidade]`; incluir qualificados e descartados, ordenados por `opportunity_score` decrescente. Entregar o link ao utilizador.

Cópia de trabalho local `leads.md` (mesmas colunas) para controlo de estado, já que o conector do Drive não edita células:

```markdown
| # | Nome | Tipo | Nota | Aval. | E-mail | Telefone | Site atual | Score | Estratégia | Motivo | Estado | URL nova |
```

Estados possíveis: `novo`, `redesenhado`, `publicado`, `proposta enviada`. Quando um estado mudar (redesenhar/publicar/proposta), regenerar a folha do Google com os dados acumulados e atualizar o `dashboard.html` (skill `dashboard-leads`). Nunca sobrescrever leads antigos — apenas acrescentar e atualizar.

## Boas práticas

- Trabalhar por região dá vantagem: menos concorrência na oferta e conhecimento local.
- Enquanto o browser trabalha, não interromper o fluxo com perguntas — só reportar a tabela final.
- Se o Google Maps pedir login/captcha, pausar e avisar o utilizador.
