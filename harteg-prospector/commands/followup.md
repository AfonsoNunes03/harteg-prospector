---
description: Gera follow-up para propostas sem resposta há 3+ dias (1 por lead, nunca repete)
argument-hint: "[nome do cliente] — opcional, padrão: todos os elegíveis"
---

Gera follow-ups educados para propostas paradas, seguindo a skill `proposta-email`.

## Passos

1. **Verifica respostas ANTES**: corre a lógica do `/respostas` (procura no Gmail via conector) para não fazer follow-up a quem já respondeu — quem respondeu passa a estado `respondeu` e sai da lista.
2. Seleciona os elegíveis: leads com estado `proposta`, data de envio há **3+ dias**, e SEM follow-up registado (procura "follow-up" no campo `obs` da base de dados/`leads.md`). Se `$ARGUMENTS` indicar um cliente, restringe a ele (mas respeita a regra de nunca repetir follow-up).
3. Para cada elegível, escreve o follow-up — máximo 4 linhas, tom de quem lembra com gentileza, nunca cobra:
   - Referência leve ao primeiro e-mail ("escrevi-te na semana passada sobre o site").
   - Pergunta única: "conseguiste ver a página que preparei?" + o mesmo link da capa (único link).
   - Sem preço, sem urgência, sem "última oportunidade". Passar pela checklist anti-spam da skill.
   - Nunca afirmar consentimento prévio ou que o lead pediu este contacto.

## Aprovação humana obrigatória (BLOQUEANTE — antes de criar rascunho ou enviar seja o que for)

Aplica exatamente a mesma regra do comando `/proposta`:

1. Apresenta no chat o lote inteiro de follow-ups elegíveis, cada um com nome do lead, e-mail, assunto e corpo integral.
2. Termina com: **"Confirmas o envio destes follow-ups? Responde PROPOR para continuar."**
3. Só `PROPOR` autoriza avançar; qualquer outra resposta cancela. Aprovação parcial do lote (ex.: só um nome) é válida e restringe-se a esse follow-up.
4. Nunca infiras a confirmação a partir do pedido inicial `/followup`.

## Criação dos rascunhos (só depois da confirmação `PROPOR`)

4. Cria os rascunhos no Gmail (mesmo modo do config — criar rascunho nunca envia por si só). **1 follow-up por lead, para sempre** — se não responder ao follow-up, o lead é marcado como frio manualmente pelo utilizador no dashboard.
5. Regista em cada lead: `obs` += "Follow-up enviado em [data]" (na base de dados via API do dashboard se estiver a correr, senão diretamente no SQLite/`leads.md`).

## Saída

Lista: follow-ups criados, leads que responderam entretanto (celebra!), e leads sem resposta que já receberam follow-up (sugerir marcar como frio ou tentar WhatsApp). Oferece agendar `/respostas` + `/followup` como verificação diária automática.
