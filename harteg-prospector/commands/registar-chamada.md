---
description: Regista o resultado de uma cold call (estado, decisor, interesse, próxima ação)
argument-hint: "[cliente]"
---

Regista o resultado de uma chamada seguindo a skill `cold-call`.

## Passos

1. Identifica o cliente por `$ARGUMENTS` ou pergunta qual, se vazio.
2. Pergunta ao utilizador (só o necessário conforme a resposta — não interrogues por todos os campos se a chamada nem foi atendida):
   - Contacto realizado? Decisor contactado? Nome do decisor (se agora confirmado)?
   - Resultado da chamada (um dos estados de `call_status` da skill `cold-call`).
   - Interesse demonstrado (website, CRM, chatbot), necessidades mencionadas, urgência, canal preferido.
   - Próxima ação e data do próximo contacto, se aplicável.
   - Notas livres da conversa.
3. Atualiza `prospector.db` (upsert, skill `dashboard-leads`): `call_status`, `decision_maker`,
   `call_attempts` (+1), `interest_status`, `call_notes`, `preferred_contact_channel`,
   `last_call_at`/`last_contact_at` (agora), `next_contact_at`. Também atualiza o `status`
   do pipeline (não confundir com `call_status`): se `interest_status` for um dos valores
   de interesse (`INTERESSADO_EM_CONCEITO`/`INTERESSADO_EM_DEMO`/`INTERESSADO_EM_REUNIAO`) →
   `status = 'interessado'`; senão, se ainda estava em `status = 'novo'` e houve qualquer
   contacto (mesmo sem atender) → `status = 'contacto'`. Nunca recuar um lead que já esteja
   mais à frente no pipeline (ex.: já em `conceito` ou `redesenhado`).
4. Se o `interest_status` registado for `INTERESSADO_EM_CONCEITO` ou `INTERESSADO_EM_DEMO`,
   informa explicitamente que isto já satisfaz uma condição do portão de produção (skill
   `portao-producao`) e sugere o passo seguinte: `/criar-conceito [cliente]` ou aguardar
   aprovação humana da demo.
5. **Fase 2** — se o `call_status` registado for `CLIENTE_AUTORIZOU_SITE`, grava também
   `production_approved=1, approval_source='CALL', approval_date` (hoje),
   `approval_notes` (notas da chamada), `approved_by='HUMAN'` na mesma atualização (ver
   skill `cold-call`, secção "Autorização de produção via chamada"). Informa explicitamente
   que a produção está agora autorizada e sugere `/criar-site [cliente]` (se `SEM_SITE`) ou
   `/redesenhar [cliente]` (se `SITE_FRACO`) — ou, mais simples, abrir o dashboard e usar o
   botão "Gerar site"/"Redesenhar site" que já aparece desbloqueado no Kanban.
6. Se forem 3+ tentativas sem resposta (`NAO_ATENDEU` acumulado), sugere `HUMAN_REVIEW` ou descarte manual — nunca continues a insistir sozinho sem o utilizador decidir.

## Saída

Confirma os campos atualizados e o próximo passo sugerido (nova tentativa agendada, `/criar-conceito`, aguardar aprovação de demo, ou marcar como frio).
