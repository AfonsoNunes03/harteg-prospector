---
name: cold-call
description: Esta skill deve ser usada para preparar o guião de uma chamada a frio a um lead prospetado e para registar o resultado dessa chamada. Aciona quando o utilizador disser "preparar chamada", "ligar ao cliente", "guião de chamada", "registar chamada", "resultado da chamada" ou correr /preparar-chamada ou /registar-chamada.
---

# Cold call — briefing e registo

O objetivo da chamada é qualificar interesse real, não vender no primeiro contacto.
Tom: colega que reparou numa oportunidade concreta, nunca vendedor insistente.

## Estrutura do briefing (`/preparar-chamada`)

Gerar sempre estas secções, só com factos confirmados (nunca inventar):

1. **Identificação**: nome do negócio, nicho, localização.
2. **Situação web atual**: `current_website_url` ou "sem website próprio confirmado" — e o `motivo`/`opportunity_type`.
3. **Sinal positivo real**: um facto verificável e favorável (nota Google, nº de avaliações, atividade recente, redes sociais ativas) — nunca um elogio genérico.
4. **Problema real**: o que falta ou falha (sem site, site desatualizado, sem CTA) — objetivo, sem tom crítico.
5. **Oportunidade**: em 1 frase, o que a HARTEG poderia resolver.
6. **Decisor**: nome só se `decision_maker` já estiver confirmado na base de dados; senão, indicar explicitamente "decisor por confirmar — perguntar 'falo com o(a) responsável?'".
7. **Objetivo da chamada**: qualificar interesse e agendar o próximo passo — nunca "fechar venda".
8. **Abertura natural** (1-2 frases, tom de quem liga porque reparou em algo concreto, não de script de call center).
9. **Guião de 30 a 60 segundos**: quem é, porque liga, o que reparou, pergunta aberta.
10. **Perguntas de qualificação**: confirma se é a pessoa certa, se o negócio está a crescer, se já tentou resolver isto antes.
11. **Perguntas sobre necessidades**: o que mais falta hoje na presença online do negócio.
12. **Perguntas sobre geração de leads**: como é que os clientes atuais os encontram hoje.
13. **Interesse em CRM**: pergunta leve, ex. "hoje como organiza os pedidos/marcações que chegam?"
14. **Interesse em chatbot**: pergunta leve, ex. "faz sentido responder a perguntas simples fora de horas, automaticamente?"
15. **Objeções prováveis + respostas honestas**: 2-3 objeções típicas do nicho (preço, "já tenho Instagram", "não tenho tempo") com respostas honestas — nunca manipuladoras, nunca prometendo o que não se sabe.
16. **Próximo passo**: proposto conforme a resposta (agendar conceito, agendar demo, follow-up, encerrar).
17. **Factos que NÃO podem ser afirmados**: lista explícita do que não está confirmado (preços, prazos, resultados de outros clientes) — para o utilizador nunca inventar durante a chamada.

Tom: português de Portugal natural, frases curtas, sem linguagem agressiva, manipuladora ou robótica.

## Registo do resultado (`/registar-chamada`)

Campos a recolher do utilizador (perguntar só o que for relevante ao resultado):

- `call_status` (ver estados abaixo)
- `decision_maker` (nome, se agora confirmado)
- `call_attempts` (incrementa sempre)
- `interest_status`, necessidades mencionadas (`call_notes`), interesse em website/CRM/chatbot
- `preferred_contact_channel`, urgência
- `next_contact_at` (data do próximo contacto, se aplicável)

### Estados de `call_status`

`NAO_CONTACTADO` (padrão inicial) · `NAO_ATENDEU` · `LIGAR_MAIS_TARDE` · `SEM_DECISOR` ·
`PEDIU_EMAIL` · `INTERESSADO_EM_CONCEITO` · `INTERESSADO_EM_DEMO` · `INTERESSADO_EM_REUNIAO` ·
`FOLLOWUP_AGENDADO` · `SEM_INTERESSE` · `JA_TEM_FORNECEDOR` ·
`CLIENTE_INTERESSADO` · `CLIENTE_AUTORIZOU_CONCEITO` · `CLIENTE_AUTORIZOU_DEMO` ·
`CLIENTE_AUTORIZOU_SITE` · `CLIENTE_PEDIU_ORCAMENTO` (Fase 2).

`interest_status` usa os mesmos valores de interesse (`INTERESSADO_EM_CONCEITO`,
`INTERESSADO_EM_DEMO`, `INTERESSADO_EM_REUNIAO`) — estes são os que autorizam o portão
de produção (skill `portao-producao`) a avançar para `/criar-conceito` ou aprovação de demo.

**Nota sobre nomes (Fase 2)**: dos 7 resultados de chamada pedidos no briefing da Fase 2,
só 5 entram como valores novos — `CLIENTE_PEDIU_EMAIL` e `CLIENTE_PEDIU_REUNIAO` NÃO são
adicionados porque já existe um resultado equivalente (`PEDIU_EMAIL` e
`INTERESSADO_EM_REUNIAO`, respetivamente); usa sempre o valor já existente em vez de criar
uma segunda grafia para o mesmo resultado real.

### Autorização de produção via chamada (Fase 2)

Quando o resultado da chamada for um destes, atualiza também `interest_status` (mesma
lógica de sempre — nunca inferir, só registar o que o lead confirmou explicitamente):

- `CLIENTE_AUTORIZOU_CONCEITO` → `interest_status='INTERESSADO_EM_CONCEITO'` (já autoriza o portão, sem alterações a `portao_producao.py`).
- `CLIENTE_AUTORIZOU_DEMO` → `interest_status='INTERESSADO_EM_DEMO'` (idem).
- `CLIENTE_AUTORIZOU_SITE` → é o ÚNICO resultado que também grava, na mesma atualização,
  `production_approved=1, approval_source='CALL', approval_date=<hoje>,
  approval_notes=<notas da chamada>, approved_by='HUMAN'` — desbloqueia diretamente o
  botão "Gerar site"/"Redesenhar site" no dashboard (skill `dashboard-leads`, secção Fase 2)
  sem precisar de conceito nem demo. Usa exatamente este `approval_source='CALL'` — o
  modal "Autorizar produção" do dashboard usa `'MANUAL'` para distinguir uma autorização
  registada fora de uma chamada.
- `CLIENTE_INTERESSADO`/`CLIENTE_PEDIU_ORCAMENTO` só espelham em `interest_status` para
  consistência de leitura — não autorizam o portão sozinhos (interesse genérico ou pedido
  de orçamento não é o mesmo que aprovação explícita de produção).

## Regras

- Nunca marcar `INTERESSADO_EM_DEMO`/`INTERESSADO_EM_CONCEITO`/`CLIENTE_AUTORIZOU_SITE` sem o utilizador confirmar explicitamente que foi isso que o lead disse — não inferir de um "talvez".
- Atualizar sempre `last_call_at`/`last_contact_at` e, se agendado, `next_contact_at`.
- Um lead com 3+ `NAO_ATENDEU` sem resposta deve ser sugerido para `HUMAN_REVIEW` ou descarte manual — nunca insistir indefinidamente sozinho.
