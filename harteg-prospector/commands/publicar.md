---
description: Publica as páginas redesenhadas na Hostinger e devolve os URLs públicos
argument-hint: "[nome do cliente ou todos]"
---

Publica páginas na Hostinger seguindo a skill `deploy-hostinger`.

## Passos

1. Lê `prospector-config.json`. Se os dados da Hostinger não estiverem preenchidos, recolhe-os agora (utilizador, domínio, servidor — e orienta o utilizador a preencher a palavra-passe diretamente no config, nunca no chat) — não avances sem eles.
2. Determina o que publicar: `$ARGUMENTS` (um cliente ou "todos"), ou lista as páginas com estado `redesenhado` em `leads.md` e pergunta.
3. **Gera a página-capa de cada cliente**: preenche `references/capa-proposta-template.html` (skill `proposta-email`) com os dados do lead + assinatura do config e guarda como `sites/[slug]/proposta.html`. É ela que vai no e-mail de proposta.
4. **Publica seguindo a skill `deploy-hostinger`**, por esta ordem: tenta o FTP silencioso da sandbox; se a rede bloquear, usa o publicador automático local — garante os 4 ficheiros do publicador na pasta, monta a `fila-publicacao.txt` com página (`index.html`) e capa (`proposta.html`) de cada cliente e aguarda ~90s: a tarefa agendada publica sozinha (confirma a fila renomeada e o `publicador-log.txt`). Se a tarefa ainda não foi instalada, pede o duplo clique único no `instalar-publicador.bat`. Sem hPanel, sem login, palavra-passe só no config.
5. **Verificação HTTPS (bloqueante)**: abre cada URL com `https://` e confirma que carrega com cadeado válido. Se o HTTPS falhar, segue a secção "HTTPS obrigatório" da skill `deploy-hostinger` (SSL gratuito no hPanel) antes de considerar publicado — link `http://` NUNCA vai para o cliente.
6. Atualiza `leads.md` e a base de dados do dashboard: estado `publicado` + URL pública nova.

## Saída

Lista, por cliente: URL da página nova e URL da capa (`.../proposta.html`), ambas testadas em https. Sugere o próximo passo: `/proposta` para enviar os e-mails.
