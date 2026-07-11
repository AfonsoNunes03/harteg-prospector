# Guião de teste manual — responsividade (Fase 2)

Este guião existe porque a validação de responsividade da Fase 2 é **deliberadamente
manual** — o projeto segue a convenção "zero dependências, só Python padrão + JS
vanilla", e testar responsividade a sério exigiria um browser automation tool
(Playwright/Puppeteer via Node), que introduziria uma dependência nova. Decisão
confirmada com o utilizador: sem ferramentas automáticas nesta fase.

Os testes automatizados (`scripts/testar_conteudo_fase2.py` e outros) verificam o
**modelo de dados** e a **presença estrutural** dos controlos (campos
`desktop_validated`/`tablet_validated`/`mobile_validated`/`responsive_status`, botões
Desktop/Tablet/Mobile no editor/comparador/drawer) — nunca a renderização real em cada
largura. Este guião cobre essa parte.

## Breakpoints obrigatórios

| Categoria | Larguras |
|---|---|
| Desktop | 1440px · 1280px |
| Tablet | 1024px · 768px |
| Mobile | 430px · 390px · 360px |

Usa as ferramentas de dispositivo do browser (Chrome DevTools → Toggle device toolbar,
ou Firefox Responsive Design Mode) para simular cada largura exatamente.

## O que validar em cada superfície

### 1. Um site gerado (`sites/[slug]/[slug].html`)

Por cada um dos 7 breakpoints:

- [ ] sem scroll horizontal;
- [ ] tipografia legível (sem texto demasiado pequeno);
- [ ] botões com tamanho adequado para toque (mobile/tablet);
- [ ] menu adaptado (hamburger ou equivalente em mobile/tablet);
- [ ] imagens responsivas, sem cortes nem distorção, dimensões corretas;
- [ ] formulário (se existir) utilizável, sem campos cortados, em modo seguro (sem enviar de facto);
- [ ] hero sem cortes de texto;
- [ ] CTAs visíveis sem scroll adicional;
- [ ] botão WhatsApp flutuante (se existir) não tapa conteúdo nem outros CTAs;
- [ ] grelhas passam corretamente de múltiplas colunas para uma coluna;
- [ ] rodapé legível;
- [ ] sem elementos fora do viewport;
- [ ] sem sobreposição de elementos;
- [ ] contraste adequado (texto sobre fundo);
- [ ] navegação por teclado funcional (Tab percorre os elementos interativos em ordem lógica);
- [ ] estados `:hover` nunca são a única forma de aceder a uma ação (tudo também funciona por clique/toque direto).

Regista o resultado no drawer "Validar responsividade" do dashboard (Sites → abrir o
site → Validar responsividade): um checkbox + notas por categoria (desktop/tablet/
mobile), e um `responsive_status` final (`PENDING`/`FAILED`/`NEEDS_FIX`/`PASSED`).
**"Preparar envio" só fica disponível com `responsive_status = PASSED`.**

### 2. Redesign — comparar antigo vs novo

Abre `comparar.html` (ou a vista "Comparador" do dashboard) para o cliente redesenhado:

- [ ] o novo site melhora claramente a experiência mobile face ao antigo;
- [ ] o novo site não copia problemas de responsividade do antigo;
- [ ] o site antigo **nunca é editado** — os botões Desktop/Tablet/Mobile no lado
      "Antes" só mudam a largura de pré-visualização, para comparação, nunca o conteúdo;
- [ ] testa a coluna "Antes" e a coluna "Depois" nos 7 breakpoints, lado a lado.

### 3. Editor (`sites/[slug]/[slug]-editor.html`)

- [ ] os botões Desktop/Tablet/Mobile na barra do topo mudam só a largura da área de
      pré-visualização (`#pe-viewport`), nunca o conteúdo real;
- [ ] a edição de texto/imagem continua a funcionar em qualquer uma das 3 larguras;
- [ ] depois de "Exportar página", abre o ficheiro exportado (`index.html`) e confirma,
      por "Ver código-fonte" (View Source) no browser, que **não existe** nenhuma `<div
      id="pe-viewport">` nem qualquer nó `#pe-bar`/`#pe-style`/`#pe-script`/`#pe-file` —
      o ficheiro publicável tem de estar completamente limpo;
- [ ] um cliente editado **antes** desta fase só ganha os botões depois de correres
      `/editor [cliente]` outra vez (o script é copiado para dentro do ficheiro gerado,
      não é partilhado — editar `editor-visual.md` não retroage a ficheiros já gerados).

### 4. Dashboard — página Sites e drawer, em ecrã pequeno

- [ ] a página Sites (grelha de cartões) é utilizável em tablet (768/1024px) e em mobile
      (390/430px) — sem scroll horizontal desnecessário;
- [ ] o drawer de site/pedido (`abrirPainelSite`) abre corretamente e é utilizável em
      ecrã pequeno (formulários de "Marcar como concluído"/"Validar
      responsividade"/"Auditar" sem campos cortados);
- [ ] os 4 modais novos (`Gerar site`/`Redesenhar site`, `Produção bloqueada`,
      `Autorizar produção`, `Preparar envio`) abrem centrados, com overlay, sem
      ultrapassar a largura do ecrã em mobile;
- [ ] Escape fecha qualquer um dos modais/drawer abertos;
- [ ] nenhum `alert()`/`confirm()`/`prompt()` nativo aparece em nenhum destes fluxos.

## Como reportar o resultado

Depois de percorrer este guião para um cliente, regista o estado final diretamente no
dashboard (drawer → "Validar responsividade"), preenchendo os 3 checkboxes + notas e
escolhendo o `responsive_status` final. Não há nenhum passo automatizado a substituir
aqui — o registo humano honesto é a única garantia de qualidade desta fase.
