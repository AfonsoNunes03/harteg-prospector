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
5. Envio conforme o modo do config:
   - **rascunho** (padrão): cria o rascunho pelo conector do Gmail e informa que está pronto para revisão na caixa de rascunhos.
   - **enviar direto**: se o conector do Gmail não oferecer envio direto, usa o Claude in Chrome no Gmail web para enviar, ou cria o rascunho e avisa o utilizador.
6. Atualiza `leads.md` e a base de dados do dashboard: estado `proposta` + data de envio.

## Saída

Resume: quantas propostas criadas/enviadas e para quem, com o link da capa de cada uma. Lembra o utilizador: `/respostas` verifica quem respondeu (dá para agendar diariamente) e `/followup` trata de quem está 3+ dias sem responder.
