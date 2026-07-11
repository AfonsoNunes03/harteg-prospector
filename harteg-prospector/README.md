# Harteg Prospector

Prospeção semiautomática de clientes com sites fracos: encontra, redesenha, publica e propõe.

## O ciclo

1. `/setup` — corre uma vez: assinatura, nichos padrão, dados do hPanel da Hostinger (com teste de publicação).
2. `/prospectar [nicho] [cidade]` — procura no Google Maps negócios com nota ≥ 4.7 e site fraco, e gera `leads.md` com e-mail, motivo e ranking (padrão: 10 leads).
3. `/redesenhar` — recria as páginas dos 5+ melhores leads com estética premium, mantendo o conteúdo, logótipo e paleta reais do cliente.
4. `/editor [cliente]` — gera a versão editável no browser (textos e imagens) com exportação da página final.
5. `/publicar [cliente|todos]` — publica em `dominio.com/clientes/[slug]/`, gera a página-capa de apresentação (antes/depois personalizado, `proposta.html`) e só conclui com HTTPS validado.
6. `/proposta [cliente|todos]` — escreve o e-mail (rapport, sem preço), passa pela checklist anti-spam e cria o rascunho no Gmail com a página-capa como único link.
7. `/respostas` — verifica no Gmail quem respondeu e atualiza o dashboard sozinho (dica: agenda a verificação diária).
8. `/followup [cliente]` — 3+ dias sem resposta? Gera o follow-up gentil (1 por lead, nunca repete) já verificando quem já respondeu.
9. `/contrato [cliente]` — cliente fechou negócio? Gera a minuta do contrato (pronta para PDF) com os dados do negócio e deixa o rascunho no Gmail.

## Manual e publicação automática

O pacote inclui `manual.html` — o manual completo do utilizador, copiado para a pasta no `/setup` e **atualizado a cada versão do plugin**. A publicação na Hostinger é automática: palavra-passe preenchida uma vez no `prospector-config.json` + `publicar-agora.bat` (2 cliques) quando a rede da sandbox não alcança o FTP — sem login no hPanel.

## Dashboard local

O plugin mantém um painel de controlo na tua pasta: `prospector.db` (base de dados SQLite) + `dashboard.html`. Duplo clique em `iniciar-dashboard.bat` (requer Python) abre o painel completo em http://localhost:8765 — kanban com drag & drop, edição, eliminação, funil, comparador antes/depois integrado, follow-ups, controlo de contratos (pendente/enviado/assinado) e painel financeiro (recebido, a receber e MRR das manutenções), tudo guardado na base de dados.

O Pipeline tem dropdowns pesquisáveis de nicho e de concelho/cidade (com o corredor Tomar–Coimbra em destaque) e deteta automaticamente leads/empresas duplicadas antes de os gravar.

## Gerar e gerir sites a partir do Kanban

Cada cartão `SEM_SITE`/`SITE_FRACO` no Kanban tem um botão **"Gerar site"** ou **"Redesenhar site"**, mas este botão nunca cria o site sozinho:

1. Fica desativado até o cliente ter autorizado a produção (por chamada ou pelo modal "Autorizar produção").
2. Ao clicar, cria só um **pedido** (`PENDING_GERACAO`) e mostra o comando exato a copiar (ex.: `/criar-site nome-do-cliente`).
3. **Tu corres esse comando manualmente no Claude Code** — o dashboard nunca invoca o Claude Code sozinho.
4. Depois de o comando terminar, o pedido passa a `GERADO` e o site fica disponível na página **Sites**.

Na página Sites geres tudo: abrir o site, editar (com pré-visualização Desktop/Tablet/Mobile), comparar antes/depois (para redesigns), auditar (`/auditar-site`, também executado manualmente) e validar a responsividade. **"Preparar envio" só fica disponível depois de a responsividade passar** nos três formatos — e mesmo aí só prepara uma mensagem de e-mail/WhatsApp para copiares ou um rascunho, nunca envia nada automaticamente.

## Requisitos

- Extensão Claude in Chrome ligada (prospeção no Maps e fallback de deploy)
- Conector do Gmail (rascunhos de proposta)
- Pasta ligada no Cowork (armazena config, leads e sites)
- Hospedagem Hostinger com acesso ao hPanel

## Onde ficam os dados

Tudo na pasta ligada: `prospector-config.json` (preferências e credenciais — a palavra-passe do hPanel fica em texto no teu computador), `leads.md` (pipeline) e `sites/[slug]/` (páginas criadas).

## Proveniência

Harteg Prospector é uma adaptação mantida pela HARTEG, baseada no projeto original [Prospector de Sites](https://github.com/ArrecheNeto/PROSPECTOR-DE-SITES), criado por Helio Arreche / ArrecheNeto.

Principais adaptações realizadas nesta versão:

- rebrand para Harteg Prospector;
- tradução do conteúdo de português do Brasil para português europeu;
- adaptação da hospedagem de HostGator para Hostinger;
- adaptação do enquadramento fiscal e de dados pessoais do contexto brasileiro para o contexto português (NIF, euro, formato de contacto português).

Esta nota não constitui uma declaração de licenciamento para exploração comercial; a posição de licenciamento do projeto está em avaliação.
