---
name: conceito-rapido
description: Esta skill deve ser usada para criar uma prova visual de baixo custo (conceito) de um lead promissor, antes de investir na produção completa do site. Aciona quando o utilizador disser "conceito", "prova de conceito", "mockup rápido" ou correr /criar-conceito.
---

# Conceito rápido

Uma prova visual barata para validar a direção com o cliente — não um website completo.
O objetivo é gastar pouco tempo/tokens para confirmar interesse antes do investimento
maior do `/redesenhar`/`/criar-site`.

## O que o conceito inclui

1. **Diagnóstico** (3-5 frases): o que falta ou falha hoje na presença online do negócio, com base nos dados reais recolhidos na prospeção.
2. **Direção visual**: 1 parágrafo descrevendo o estilo proposto (ex.: "clínico, claro, tons quentes neutros com um acento em [cor da marca, se existir]").
3. **Paleta**: 3-5 cores (a da marca, se identificável, + neutros + 1 acento).
4. **Tipografia**: 1 serifada + 1 sans-serif (mesmo padrão da skill `redesign-premium`).
5. **Hero**: título proposto (benefício, não rótulo), subtítulo, CTA.
6. **Estrutura das secções**: lista das secções propostas (ex.: Hero, Prova social, Serviços, Sobre, Contacto) — sem desenvolver todas, só nomear e justificar em 1 linha cada.
7. **CTA principal**: qual é e para onde aponta (WhatsApp do lead, se conhecido).
8. **Mockup desktop**: 1 ficheiro HTML estático simples mostrando hero + 1-2 secções — SEM navegação funcional, SEM formulários, SEM JS além do essencial de layout.
9. **Mockup mobile**: a mesma composição adaptada a 375px (pode ser o mesmo ficheiro com um toggle simples de largura, não duas páginas separadas).
10. **Principais melhorias**: lista de 3-5 pontos concretos face à situação atual.
11. **Proposta de funcionalidades**: nomear se faz sentido CRM (desativado/planeado) e chatbot (desativado/FAQ) para este cliente — só como proposta escrita, nunca implementado aqui.

## O que o conceito NUNCA inclui

Backend, CRM real, chatbot real, formulários de produção, analytics, publicação, ou o
website completo — isso é sempre trabalho de `/criar-site`/`/redesenhar`, depois de
aprovado. Nenhum facto inventado: preços, serviços, testemunhos ou credenciais que não
estejam confirmados na base de dados do lead.

## Guardar

`conceitos/[slug]/mockup.html` + `conceitos/[slug]/diagnostico.md` na pasta ligada.
Atualizar `prospector.db`: `concept_status` (`nao_iniciado` → `criado` → `aprovado`/`rejeitado`),
`concept_path`, `concept_approved`.
