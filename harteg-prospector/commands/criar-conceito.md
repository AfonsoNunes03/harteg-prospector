---
description: Gera uma prova visual de baixo custo (conceito rápido) para um lead promissor, antes do site completo
argument-hint: "[cliente]"
---

Cria um conceito rápido para o lead indicado, seguindo a skill `conceito-rapido`.
**Não é um website completo** — é uma prova visual de baixo custo para validar direção
antes de investir na produção completa.

## Portão de entrada

Antes de começar, confirma que o lead tem `interest_status` favorável (`INTERESSADO_EM_CONCEITO`
ou `INTERESSADO_EM_DEMO`) ou `outreach_strategy = CONCEITO_FIRST` — se não houver nenhum sinal
de interesse registado, avisa o utilizador e pergunta se quer mesmo avançar sem isso (ex.:
está a testar a ferramenta). Isto não é o portão de produção completa (esse é só para
`/criar-site`/`/redesenhar`), mas mesmo um conceito rápido gasta tempo/tokens — não o faças
às cegas para toda a base de leads.

## Passos

1. Identifica o cliente por `$ARGUMENTS` ou lista os leads elegíveis (interesse registado, sem conceito ainda) e pergunta qual.
2. Lê os dados reais do lead em `prospector.db`: nome, nicho, cidade, `current_website_url` (se existir), fotos/logótipo conhecidos, paleta se houver, `motivo`.
3. Gera o conceito seguindo a skill `conceito-rapido` na íntegra: diagnóstico, direção visual, hero, paleta, tipografia, estrutura das secções, CTA, mockup desktop, mockup mobile, principais melhorias propostas, proposta de funcionalidades (incluindo se faz sentido CRM/chatbot — sem os implementar).
4. Guarda tudo em `conceitos/[slug]/` na pasta ligada (ficheiro único de mockup + um resumo em markdown do diagnóstico).
5. Atualiza `prospector.db`: `concept_status = 'criado'`, `concept_path`, `status = 'conceito'` (pipeline), e o `dashboard.html` (skill `dashboard-leads`).

## Saída

Apresenta o mockup e o resumo do diagnóstico. Lembra: o conceito precisa de `/aprovar-conceito
[cliente]` (aprovação humana explícita) antes de qualquer produção completa poder avançar — o
portão de produção (skill `portao-producao`) bloqueia sem isso.
