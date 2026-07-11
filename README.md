# Harteg Prospector — Marketplace de plugins da Harteg

Plugin para Claude (Cowork / Claude Code) que corre o ciclo completo de prospeção e venda de sites:

**Encontrou → Refez → Publicou → Ofereceu.**

1. `/prospectar` — percorre o Google Maps à procura de negócios bem avaliados (nota ≥ 4.7) com site fraco e e-mail público, e guarda os leads numa folha de cálculo do Google Sheets.
2. `/redesenhar` — recria as páginas dos leads com estética premium: conteúdo real melhorado, fotos e logótipo originais, secções novas relevantes. Gera também o editor visual e o comparador antes/depois.
3. `/editor` — edita textos e imagens da página diretamente no browser e exporta a versão final.
4. `/publicar` — publica as páginas na tua hospedagem Hostinger e devolve os URLs públicos.
5. `/proposta` — escreve o e-mail de proposta (rapport real, sem preço) e cria o rascunho no teu Gmail.
6. `/setup` — configura tudo uma única vez (assinatura, nichos, ligação à Hostinger).

O dashboard local tem filtros por nicho/concelho (com o corredor Tomar–Coimbra em destaque), deduplicação automática de leads, e um botão "Gerar site"/"Redesenhar site" no Kanban — que cria um pedido e mostra o comando exato para correres tu mesmo no Claude Code (o dashboard nunca corre nada sozinho). A página Sites reúne o editor, o comparador, a auditoria e a validação de responsividade Desktop/Tablet/Mobile antes de qualquer proposta ser preparada.

## Como instalar

No Claude Code:

```
/plugin marketplace add AfonsoNunes03/harteg-prospector
/plugin install harteg-prospector@harteg-plugins
```

No Claude Cowork (desktop): Definições → Plugins → Adicionar marketplace → cola o URL deste repositório → instala o **harteg-prospector**.

## Requisitos

- Claude Cowork (ou Claude Code) com a extensão Claude in Chrome ligada
- Conector do Gmail e do Google Drive
- Uma pasta ligada no Cowork (config, leads e sites ficam lá)
- Hospedagem Hostinger com acesso ao hPanel

## Segurança

A palavra-passe do hPanel nunca é escrita no chat: preenches o campo `"senha"` no ficheiro `prospector-config.json`, que fica apenas no teu computador.

## Proveniência

Harteg Prospector é uma adaptação mantida pela HARTEG, baseada no projeto original [Prospector de Sites](https://github.com/ArrecheNeto/PROSPECTOR-DE-SITES), criado por Helio Arreche / ArrecheNeto.

Principais adaptações realizadas nesta versão:

- rebrand para Harteg Prospector;
- tradução do conteúdo de português do Brasil para português europeu;
- adaptação da hospedagem de HostGator para Hostinger;
- adaptação do enquadramento fiscal e de dados pessoais do contexto brasileiro para o contexto português (NIF, euro, formato de contacto português).

Esta nota não constitui uma declaração de licenciamento para exploração comercial; a posição de licenciamento do projeto está em avaliação.

---

Criado por [Afonso Nunes](https://github.com/AfonsoNunes03)
