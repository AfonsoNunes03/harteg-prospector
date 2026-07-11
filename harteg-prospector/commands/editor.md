---
description: Gera o editor visual de uma página redesenhada (editar textos e imagens no browser e exportar)
argument-hint: "[nome do cliente]"
---

Gera a versão editável de uma página redesenhada.

## Passos

1. Identifica o cliente por `$ARGUMENTS` ou, se vazio, lista as pastas em `sites/` e pergunta qual página editar.
2. Lê `sites/[slug]/[slug].html`.
3. Cria (ou regenera) `sites/[slug]/[slug]-editor.html`: uma cópia da página com a camada de edição injetada antes de `</body>`. O script completo da camada de edição está em `references/editor-visual.md` da skill `redesign-premium` — usa-o exatamente como está.
4. Apresenta o ficheiro `[slug]-editor.html` ao utilizador e explica em 4 linhas como usar:
   - Abre o ficheiro no browser; clica em qualquer texto para editar diretamente na página.
   - Clica em qualquer imagem para a trocar por um ficheiro do computador (fica incorporada na página).
   - Botões Desktop/Tablet/Mobile na barra do topo só mudam a largura da pré-visualização (Fase 2) — úteis para validar responsividade sem sair do editor, nunca alteram o conteúdo.
   - Botão "Exportar página" transfere o HTML final limpo (sem o editor, sem o controlo de largura) — substitui a página original por ele.

   Nota: como este comando regenera sempre `[slug]-editor.html` de raiz a partir de
   `references/editor-visual.md`, um cliente já editado antes da Fase 2 só ganha os
   botões Desktop/Tablet/Mobile depois de correres `/editor [cliente]` outra vez.
5. Se o utilizador disser que terminou a edição e enviar/guardar o ficheiro exportado, substitui `sites/[slug]/[slug].html` pelo conteúdo exportado antes de publicar.
