---
name: redesign-premium
description: Esta skill deve ser usada ao redesenhar o site de um cliente prospetado — criar uma versão nova, premium e de alta conversão da página existente, mantendo conteúdo, logótipo e paleta do cliente. Aciona quando o utilizador disser "redesenhar site", "melhorar página", "refazer o site do cliente" ou correr /redesenhar ou /editor.
---

# Redesign premium de páginas

Criar uma NOVA VERSÃO da página do cliente — não uma página nova. O cliente precisa de reconhecer o próprio negócio, só que elevado ao padrão que o seu faturamento merece.

## Regras invioláveis

1. **Nenhum FACTO inventado — mas o texto deve ser MELHORADO.** Todo o serviço, credencial, número, morada e contacto vem do site original (ou do perfil do Google). Sem dados fictícios, sem testemunhos criados, sem serviços que o cliente não ofereça. Porém o TEXTO não é copiado tal e qual: reescreve com melhor copy — títulos mais fortes, frases mais claras, hierarquia de leitura — dizendo sempre a mesma verdade que o original diz.
2. **Fotos e logótipo originais são OBRIGATÓRIOS no site novo.** Toda a foto utilizável do site existente (profissional, consultório, logótipo) deve constar na página nova, pelos URLs originais (recolhe via `img.currentSrc` no browser, percorrendo a página inteira para vencer o lazy-load). O cliente precisa de se reconhecer de imediato.
3. **Identidade preservada.** Manter logótipo, paleta de cores e fotos do cliente. Se a paleta original for fraca (ex.: cores puras saturadas), refina os tons — nunca troques a família de cores.
4. **Mais completo do que o original.** O site novo deve ser MUITO mais profissional e bem estruturado. Se o original tem poucas secções, CRIA as secções relevantes que faltam — desde que preenchidas só com informação real: prova social (nota + avaliações reais do Google), "como funciona o atendimento" (se dedutível do original), localização com mapa, horários (do perfil do Maps), FAQ com dúvidas respondíveis pelo conteúdo real. Secção que exigiria inventar um facto = não criar.
5. **Ficheiro único.** `sites/[slug]/[slug].html` autónomo: CSS inline no `<head>`, sem build, sem dependências além de Google Fonts.
6. **Responsividade TOTAL (inegociável).** A página será vista no telemóvel do cliente E dentro da moldura da página-capa (~1000-1500px). Tem de ser perfeita em QUALQUER largura: 360, 375, 768, 1024, 1280 e 1440px — sem scroll horizontal, sem texto a transbordar, sem imagem esticada, sem secção quebrada em nenhum destes pontos. Usar grid/flex fluidos, `clamp()` para tipografia e breakpoints testados um a um. Página que quebra nalguma largura NÃO é entregue.
7. **Editor sempre.** Todo o redesign gera também o `sites/[slug]/[slug]-editor.html` (camada de edição de `references/editor-visual.md`) — nunca entregar página sem a versão editável.
8. **Comparador sempre.** Todo o lote de redesign termina com `comparar.html` na raiz da pasta ligada, gerado a partir de `references/comparador-template.html` (substituir `__CLIENTES__` pelo array JSON; juntar aos clientes já existentes). A entrega padrão de cada cliente são 3 ficheiros: página + editor + separador no comparador.

## Estrutura da página (adaptar à profissão)

1. **Hero**: nome + especialidade, promessa clara numa linha, CTA primário (WhatsApp) visível sem fazer scroll, foto do profissional/clínica.
2. **Prova social**: nota do Google em destaque ("5.0 ★ · 121 avaliações no Google") — é real e verificável. Citar 2-3 excertos de avaliações reais do Google Maps se recolhidos.
3. **Serviços/áreas de atuação**: cartões clicáveis — cada um leva à âncora da secção detalhada ou diretamente ao WhatsApp com mensagem pré-preenchida (`https://wa.me/351912345678?text=Olá! Vim pelo site e quero saber sobre [serviço]`).
4. **Sobre**: formação e credenciais reais (geram autoridade — nunca cortar).
5. **Oferta estruturada** (quando fizer sentido): transformar "marca uma consulta" em opções de envolvimento (ex.: sessão pontual, acompanhamento 90 dias, plano semestral) — SEM preços, apenas nomes e o que incluem, todos a levar ao WhatsApp. Só criar planos que sejam agrupamento óbvio do serviço já oferecido.
6. **Localização e contacto**: morada, mapa (iframe do Google Maps), horários, telefone, redes sociais.
7. **Rodapé**: dados do profissional (ordem profissional/cédula, se existir no original).

## Copywriting (melhorar sem inventar — reescrever é obrigatório)

O texto do site novo NUNCA é o texto do site antigo colado. Reescreve tudo com técnica, dizendo apenas o que o cliente já diz/oferece:

- **Título do hero = benefício, não rótulo.** "Nutrição desportiva em Lisboa" é rótulo; "O teu treino merece resultados que se veem" é headline (com o rótulo a virar kicker/subtítulo para SEO).
- **Estrutura PAS suave** ao longo da página: tocar na dor real do público, mostrar o caminho, apresentar o serviço como solução — no tom do nicho, sem agressividade de lançamento.
- **Escaneabilidade**: ninguém lê um parágrafo de 8 linhas. Quebra em blocos de 2-3 linhas, bullets com verbo, subtítulos que contam a história sozinhos (quem só lê os títulos entende a página).
- **1 CTA por dobra**, sempre orientado à ação e ao benefício ("Quero a minha avaliação" > "Clica aqui"), todos para o WhatsApp com mensagem pré-preenchida contextual.
- **Prova social costurada**, não empilhada: nota do Google perto do CTA, citação real perto da secção a que se refere.
- **Microcopy**: legendas sob botões ("resposta em poucos minutos"), rótulos humanos em formulários e secções.
- Proibido: clichês vazios ("qualidade e compromisso", "excelência no atendimento") sem facto que os sustente; superlativos inventados; promessas de resultado que o cliente não faz.

## Barra de qualidade estrutural (o "profissional a sério")

A página pronta deve parecer feita por um estúdio de design — teste honesto: colocada ao lado de um template premium do nicho (clínicas/consultórios de alto padrão), não pode dever nada. Isto significa: grelha consistente (mesmo espaçamento entre TODAS as secções), alinhamento impecável, alternância de ritmo entre secções (fundo claro/escuro/acento, largura total/contida), imagens com tratamento coerente (mesmo raio de borda, mesma temperatura), tipografia com no máximo 2 famílias e escala harmónica, e nenhuma secção "órfã" que pareça colada de outro site.

## Padrão estético

- Tipografia: uma serifada elegante para títulos (Playfair Display, Fraunces, Lora) + uma sans-serif limpa para o corpo (Inter, Sora, DM Sans), pesos 400/600. Hierarquia forte: h1 ≥ 40px desktop / 30px telemóvel.
- Espaçamento generoso: secções com 80-120px de respiro vertical no desktop; nada encostado.
- Paleta: 1 cor da marca + neutros quentes + 1 tom de destaque para o CTA. Contraste AA no mínimo.
- Botão de WhatsApp flutuante fixo no canto inferior direito.
- Toques premium: bordas 12-16px, sombras suaves, transições de 0.2s nos hovers. Sem carrosséis, sem animações pesadas, sem JS além do essencial.
- Velocidade: a página deve abrir instantaneamente — sem bibliotecas, sem tipos de letra além de 2 famílias.

## SEO, AEO e GEO (obrigatório)

Toda página gerada por esta skill segue integralmente a skill `seo-aeo-geo`: title/meta
description/Open Graph/Schema.org (SEO), FAQ legítima e respostas diretas (AEO), e a
ficha de entidade GEO (`sites/[slug]/entidade.md`) preenchida só com dados confirmados.
Ver `/auditar-site` para a verificação formal depois de gerada a página.

## Checklist final (obrigatório antes de entregar)

- [ ] Zero texto placeholder / lorem ipsum
- [ ] Todos os links e CTAs apontam para contacto REAL do cliente
- [ ] Número de WhatsApp no formato wa.me correto (351 + número)
- [ ] Responsivo verificado em 360, 375, 768, 1024, 1280 e 1440px — zero scroll horizontal e zero quebra em TODAS
- [ ] Título e meta description preenchidos com nome + especialidade + cidade
- [ ] Comparação com o original: todo o conteúdo importante do site antigo está presente
- [ ] Logótipo e fotos ORIGINAIS do cliente presentes na página nova
- [ ] `[slug]-editor.html` gerado e `comparar.html` atualizado
- [ ] Checklist SEO/AEO/GEO da skill `seo-aeo-geo` cumprida e `entidade.md` gerado

## Editor visual e comparador

A camada de edição visual (para gerar `[slug]-editor.html`) está em `references/editor-visual.md` — injetar o script exatamente como documentado ali. O comparador antes/depois está em `references/comparador-template.html` — substituir `__CLIENTES__` pelo array JSON e guardar como `comparar.html` na raiz da pasta ligada (juntando com clientes existentes).
