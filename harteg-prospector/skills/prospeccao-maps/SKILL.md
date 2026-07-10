---
name: prospeccao-maps
description: Esta skill deve ser usada ao prospetar clientes no Google Maps — procurar negócios bem avaliados com sites fracos, qualificar leads, avaliar a qualidade de sites de terceiros e montar a folha de leads. Aciona quando o utilizador disser "prospetar", "procurar clientes", "encontrar leads", "clientes com site fraco" ou correr /prospectar.
---

# Prospeção no Google Maps

Encontrar o cliente ouro: negócio que JÁ fatura bem (nota alta, muitas avaliações) mas perde clientes por causa de um site fraco. Não se cria procura — corrige-se onde o dinheiro está a escapar.

## Fluxo (via Claude in Chrome)

1. Abrir `https://www.google.com/maps` e procurar `[nicho] em [cidade]`.
2. Percorrer os resultados um a um, por ordem. Para cada estabelecimento:
   - Abrir o perfil e ler a nota, o nº de avaliações e o link do site.
   - **Filtro 1 — potencial financeiro**: nota ≥ 4.7 E avaliações ≥ 40. Reprovou → seguinte.
   - **Filtro 2 — TEM site**: o lead PRECISA de ter um site ativo e acessível — a oferta é "uma versão muito melhor do TEU site", e o conteúdo/fotos vêm de lá. Sem site, site fora do ar ou "site" que é só um diretório de terceiros/linktree → descartar (registar o motivo) e continuar.
   - **Filtro 3 — site fraco**: abrir o site numa nova aba e avaliar pelos critérios abaixo. Site bom → descartar. Site ativo mas fraco → candidato (falta só o e-mail).
3. Parar ao atingir a meta de leads qualificados (config, padrão 10) ou após avaliar 25 estabelecimentos.
4. Saltar estabelecimentos que já estão em `leads.md` (avaliados em procuras anteriores).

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

Nome, nota, nº de avaliações, telefone, WhatsApp, e-mail, URL do site, motivo.

**WHATSAPP: recolhe SEMPRE, separado do telefone.** Fontes, por ordem: botão/link de WhatsApp no site do lead (procura `wa.me/`, `api.whatsapp.com` ou ícone de WhatsApp — extrai o número do link); número de telemóvel do perfil do Maps. Regista no formato internacional `351 + número` (ex.: `351912345678`), pronto para `wa.me`. O WhatsApp alimenta os botões do dashboard e o plano B de abordagem quando o e-mail não responde.

**E-MAIL É OBRIGATÓRIO.** A proposta vai por e-mail — lead sem e-mail público não fecha o ciclo. Procura por esta ordem: site (rodapé e página de contacto), links `mailto:`, página inicial do site onde o profissional atende, pesquisa no Google por "[nome] + email/contacto". Se NÃO encontrares e-mail: **descarta o lead, regista-o na lista de descartados (com o contacto que existir, ex. WhatsApp/Instagram) e continua a procurar o próximo** até bater a meta. Atenção: "site" que aponta para diretório de terceiros não conta como site próprio — descarta pelo Filtro 2.

## Saída — Google Sheets + leads.md local

Destino principal: FOLHA DE CÁLCULO DO GOOGLE (via conector do Google Drive: `create_file` com CSV em `textContent` e `contentMimeType: text/csv` — converte automaticamente para Sheets). Título `Leads Prospector — [nicho] [cidade]`; incluir qualificados e descartados, ordenados por potencial (nota alta + site pior). Entregar o link ao utilizador.

Cópia de trabalho local `leads.md` (mesmas colunas) para controlo de estado, já que o conector do Drive não edita células:

```markdown
| # | Nome | Nota | Aval. | E-mail | Telefone | Site atual | Motivo | Estado | URL nova |
```

Estados possíveis: `novo`, `redesenhado`, `publicado`, `proposta enviada`. Quando um estado mudar (redesenhar/publicar/proposta), regenerar a folha do Google com os dados acumulados e atualizar o `dashboard.html` (skill `dashboard-leads`). Nunca sobrescrever leads antigos — apenas acrescentar e atualizar.

## Boas práticas

- Trabalhar por região dá vantagem: menos concorrência na oferta e conhecimento local.
- Enquanto o browser trabalha, não interromper o fluxo com perguntas — só reportar a tabela final.
- Se o Google Maps pedir login/captcha, pausar e avisar o utilizador.
