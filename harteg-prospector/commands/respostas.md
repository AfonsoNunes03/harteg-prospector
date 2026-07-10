---
description: Verifica no Gmail se os clientes responderam às propostas e atualiza o dashboard
argument-hint: "[nome do cliente] — opcional, padrão verifica todos com proposta enviada"
---

Verifica respostas às propostas enviadas e atualiza o pipeline.

## Passos

1. Lê a base de dados `prospector.db` (ou `leads.md` como fallback): seleciona os leads com estado `proposta` (ou o cliente de `$ARGUMENTS`).
2. Para cada lead, procura no Gmail via conector (`search_threads`) por conversas com o e-mail do lead a partir da `dataProposta` — query típica: `from:[email do lead] after:[dataProposta]` e também a thread da proposta original (`to:[email] [primeiras palavras do assunto]`).
3. Classifica:
   - **Respondeu**: existe mensagem DO lead na thread → atualiza a base de dados (`status='respondeu'`, resumo curto da resposta em `obs`, ex.: "Respondeu 09/07: gostou, pediu valores").
   - **Sem resposta**: mantém `proposta` (o dashboard trata do alerta de follow-up).
4. Atualiza conforme a skill `dashboard-leads` (upsert na base de dados + regenerar o snapshot do `dashboard.html`) e regenera a folha do Google se houver alterações.
5. Resume para o utilizador: quem respondeu (com a essência de cada resposta), quem continua sem resposta e há quantos dias, e sugere as ações (responder ao cliente, follow-up dos parados).

## Automação (sugerir na primeira execução)

Oferece deixar isto automático com uma tarefa agendada do Cowork: "queres que verifique as respostas todos os dias de manhã e mantenha o dashboard atualizado?" — se aceitar, cria a tarefa agendada diária que executa este comando.

## Regras

- NUNCA marques `fechado` sozinho — fechar negócio envolve preço/acordo; só o utilizador confirma (aí regista `valor`).
- Não respondas e-mails automaticamente: leitura e classificação apenas. Se o utilizador quiser, oferece rascunho de resposta.
