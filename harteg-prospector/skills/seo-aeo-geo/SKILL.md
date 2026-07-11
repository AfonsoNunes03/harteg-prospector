---
name: seo-aeo-geo
description: Esta skill deve ser usada em toda a criação ou redesign de site (SEO, AEO e GEO) e na sua auditoria. Aciona quando o utilizador disser "SEO", "otimizar para IA", "aparecer no ChatGPT/Gemini", "ficha de entidade" ou ao correr /criar-site, /redesenhar ou /auditar-site.
---

# SEO, AEO e GEO

Um site da HARTEG tem de ser encontrável por três tipos de "leitor": motores de busca
tradicionais (SEO), motores de resposta direta tipo featured snippet (AEO), e modelos de
IA generativa que respondem por cima do conteúdo (GEO). Os três partilham a mesma base:
factos verdadeiros, bem estruturados, sem genérico vazio.

## SEO — checklist obrigatório

- `<title>` único: nome + especialidade + cidade.
- `meta description` (120-160 caracteres, factual, sem clickbait).
- Hierarquia de headings correta (1 único `<h1>`, `<h2>` por secção, sem saltar níveis).
- URLs/âncoras limpas, `canonical` quando aplicável, `robots` correto (nunca bloquear demos indexáveis por acidente).
- `sitemap.xml` simples quando o site tiver múltiplas páginas.
- Open Graph + Twitter Cards (título, descrição, imagem real do cliente).
- `favicon`, imagens otimizadas (dimensão real usada, sem PNGs gigantes), `alt` text factual (descreve o que a imagem realmente mostra, nunca genérico tipo "imagem1").
- `loading="lazy"` em imagens fora da primeira dobra.
- Performance: ficheiro único, sem bibliotecas pesadas, fontes limitadas a 2 famílias (herda da skill `redesign-premium`).
- Mobile-first, acessibilidade básica (contraste AA, `alt`, labels de formulário).
- Links internos entre secções/âncoras coerentes.
- **SEO local**: NAP (Nome, Área/morada, Phone) consistente entre o site, o Google Business Profile e qualquer outra fonte — nunca divergente.
- `Schema.org` (`LocalBusiness` ou o tipo mais específico do nicho) com só dados confirmados.
- Sem duplicação de conteúdo entre clientes (nenhum texto genérico copiado de cliente para cliente) e sem keyword stuffing.

## AEO — checklist obrigatório

- Respostas diretas e curtas às perguntas mais prováveis do nicho, em linguagem natural (não "otimizada" de forma robótica).
- Organizar conteúdo por intenção do visitante (o que procura, não o que a empresa quer dizer).
- Definições claras quando o serviço não é óbvio.
- Listas/passos quando ajudam a leitura rápida.
- FAQ **legítima**: só perguntas reais que o conteúdo já responde — nunca inventar perguntas só para SEO.
- Contexto local explícito (cidade, área de atuação) nas respostas.
- `FAQPage` (Schema.org) só quando existir mesmo uma secção de FAQ real; `HowTo` só quando existir mesmo um processo passo-a-passo real.
- Conteúdo estruturado de forma que um motor de resposta consiga extrair a resposta certa sem ambiguidade.

## GEO — checklist obrigatório

- Identidade da entidade clara logo no topo: quem é, o que faz, onde atua, para quem trabalha.
- Serviços confirmados (nunca listar o que não está confirmado).
- Diferenciação verificável (não "somos os melhores", mas o facto concreto que sustenta isso).
- Contactos e contexto local explícitos e consistentes com o Schema.org e o Google Business Profile.
- Estrutura semântica limpa (headings, listas, parágrafos curtos) — modelos de IA generativa leem estrutura, não só texto corrido.
- Conteúdo específico do cliente — zero genérico repetido entre clientes diferentes.
- Datas de atualização visíveis quando fizer sentido (ex.: "atualizado em [mês/ano]").
- Fontes verificáveis para qualquer afirmação (nota do Google, nº de avaliações reais).
- Ausência de claims vagos ("excelência", "qualidade superior") sem facto que os sustente.

## Ficha de entidade GEO (obrigatória em todo `/criar-site`/`/redesenhar`)

Gerar `sites/[slug]/entidade.md` a partir de `references/ficha-entidade-template.md`,
preenchendo só o que está confirmado (o resto fica `(a confirmar)`, nunca inventado):
nome oficial, nome comercial, tipo de negócio, descrição, serviços, localização, área de
atuação, telefone, e-mail, website, redes sociais, logótipo, horários confirmados, fontes,
última verificação, confiança (`ALTA`/`MEDIA`/`BAIXA`).

## Guardar scores

Depois de `/auditar-site`, guardar em `prospector.db`: `seo_score`, `aeo_score`, `geo_score`
(0-100 cada, ver critérios de bloqueio em `/auditar-site`).
