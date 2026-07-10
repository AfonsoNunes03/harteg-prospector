---
description: Escreve e envia (ou cria o rascunho d)a proposta comercial por e-mail via Gmail
argument-hint: "[nome do cliente ou todos]"
---

Envia propostas para os leads com página publicada, seguindo a skill `proposta-email`.

## Passos

1. Lê `prospector-config.json` (assinatura e modo de envio) e `leads.md`.
2. Determina os destinatários: `$ARGUMENTS`, ou todos os leads com estado `publicado` que ainda não receberam proposta. Apenas leads com e-mail confirmado — para os restantes, informa que a abordagem fica manual via WhatsApp (oferece o texto adaptado).
3. Para cada cliente, escreve o e-mail seguindo a skill `proposta-email` na íntegra, usando os dados reais do lead: elogio baseado nas avaliações do Google, o defeito específico apontado na prospeção e — como ÚNICO link — a página-capa publicada (`https://[dominio]/[pastaBase]/[slug]/proposta.html`). Se a capa não foi publicada, gera-a e publica-a agora (template na skill `proposta-email`, upload pela skill `deploy-hostinger`) antes de criar o rascunho. NUNCA menciones preço.
4. **Checklist anti-spam (bloqueante)**: valida o e-mail contra a checklist da skill `proposta-email` (1 link, sem palavras-gatilho, sem anexo, assunto-pergunta ≤ 60 carateres, primeira linha personalizada). Reescreve até passar em todos os itens.

## Aprovação humana obrigatória (BLOQUEANTE — antes de criar rascunho ou enviar seja o que for)

Nunca cries um rascunho no Gmail nem envies nada sem este passo primeiro:

1. Apresenta no chat, para CADA destinatário do lote, o conteúdo completo já pronto: **nome do lead, e-mail de destino, assunto e corpo integral do e-mail** (não um resumo).
2. Se houver mais do que um destinatário, mostra o lote inteiro de uma vez — nunca envies o primeiro enquanto ainda escreves os seguintes.
3. Termina com esta pergunta, exatamente assim:

   > **Confirmas o envio destes e-mails? Responde PROPOR para continuar.**

4. Regras da confirmação:
   - Só a resposta literal `PROPOR` autoriza avançar. Qualquer outra resposta — "sim", "ok", silêncio, ou uma resposta ambígua — **cancela a operação** para todo o lote apresentado.
   - Se o utilizador quiser aprovar só alguns do lote (ex.: "só o da Dra. Ana"), trata isso como aprovação restrita a esses — os restantes ficam por criar/enviar.
   - Nunca inferes a confirmação a partir do pedido inicial `/proposta` — é sempre um passo separado, depois de veres o conteúdo completo.
   - Nunca envies e-mails para múltiplos leads como um único lote "silencioso" — a aprovação (individual ou do lote completo mostrado) é sempre explícita.
5. Nunca afirmes no e-mail, ou em qualquer comunicação, que o destinatário deu consentimento prévio ou pediu contacto — o lead não te contactou; a abordagem é fria e deve ser tratada como tal em qualquer texto gerado.

## Envio (só depois da confirmação `PROPOR`)

5. Envio conforme o modo do config:
   - **rascunho** (padrão): cria o rascunho pelo conector do Gmail e informa que está pronto para revisão na caixa de rascunhos. Criar o rascunho NÃO envia o e-mail — o clique final de envio continua a ser do utilizador, no Gmail.
   - **enviar direto**: mesmo neste modo, o envio efetivo só acontece depois da confirmação `PROPOR` acima. Se o conector do Gmail não oferecer envio direto, usa o Claude in Chrome no Gmail web para enviar, ou cria o rascunho e avisa o utilizador.
6. Atualiza `leads.md` e a base de dados do dashboard: estado `proposta` + data de envio.

## Saída

Resume: quantas propostas criadas/enviadas e para quem, com o link da capa de cada uma. Lembra o utilizador: `/respostas` verifica quem respondeu (dá para agendar diariamente) e `/followup` trata de quem está 3+ dias sem responder.
