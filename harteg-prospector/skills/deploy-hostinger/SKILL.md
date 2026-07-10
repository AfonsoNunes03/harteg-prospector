---
name: deploy-hostinger
description: Esta skill deve ser usada ao publicar páginas na hospedagem Hostinger — upload via script local automático, FTP ou hPanel, criação de pastas por cliente, verificação do URL público e HTTPS. Aciona quando o utilizador disser "publicar", "publicar o site", "colocar no ar", "deploy", "hostinger" ou correr /publicar ou o teste de ligação do /setup.
---

# Deploy na Hostinger

Publicar páginas em `public_html/[pastaBase]/[slug]/` e garantir que o URL público `https://[dominio]/[pastaBase]/[slug]/` funciona.

## Credenciais

Tudo vem de `prospector-config.json` (bloco `hostinger`): `usuario`, `dominio`, `servidor`, `senha`, `pastaBase` (padrão `clientes`). **A palavra-passe vive SÓ nesse ficheiro, no computador do utilizador — nunca é escrita no chat, nunca é exibida em nenhuma saída, log ou comando mostrado ao utilizador.** Se a palavra-passe estiver vazia, orienta o utilizador: dashboard → separador Definições → Ligação Hostinger → colar a palavra-passe e guardar (ou editar o ficheiro à mão). Nunca pelo chat.

## Aprovação humana obrigatória

Esta skill nunca publica por iniciativa própria. Quem decide QUANDO publicar é o comando `/publicar`, que apresenta primeiro uma pré-visualização (domínio, pasta, slugs e ficheiros a enviar — nunca a palavra-passe) e só avança depois de o utilizador responder exatamente `PUBLICAR`. Se esta skill for invocada fora desse fluxo (ex.: teste de ligação do `/setup`), aplica a mesma regra: mostra o que vai ser feito e só publica depois de confirmação explícita — nunca infiras "sim" a partir do pedido inicial do utilizador.

## Método 1 — Publicador automático local (RECOMENDADO: instala uma vez, nunca mais clicas)

A rede da sandbox do Cowork NÃO alcança FTP nem o hPanel — isto aplica-se a todos os utilizadores. A publicação corre na máquina do utilizador via um publicador instalado no agendador do Windows: a cada minuto verifica a fila e publica o que houver, escondido, lendo as credenciais do config. O utilizador instala UMA vez e o /publicar passa a 100% automático.

1. **Garante os 4 ficheiros na pasta ligada** (copia de `references/` desta skill, substituindo versões antigas): `publicar-agora.ps1`, `publicar-agora.bat`, `publicador-oculto.vbs` e `instalar-publicador.bat`.
2. **Primeira vez**: pede UM duplo clique no `instalar-publicador.bat` (cria a tarefa "ProspectorPublicador" no Windows). Se der erro de permissão: botão direito → Executar como administrador. Isto acontece só uma vez.
3. **Monta a fila**: escreve `fila-publicacao.txt` na raiz da pasta ligada, uma linha por ficheiro: `caminho/local/ficheiro.html|public_html/[pastaBase]/[slug]/index.html`. Inclui página (`index.html`) e capa (`proposta.html`) de cada cliente. Em até 1 minuto o publicador sobe tudo sozinho e renomeia a fila para `fila-publicada-[data].txt` (o log fica em `publicador-log.txt`).
4. **Aguarda ~90s e verifica**: confirma se a fila foi renomeada e testa os URLs (verificação abaixo). Sem tarefa instalada, o fallback manual é o duplo clique no `publicar-agora.bat`.

## Método 2 — FTP direto da sandbox (tentar primeiro, silencioso)

Antes de acionar o utilizador, tenta publicar tu mesmo: `curl -sS --connect-timeout 15 -T [ficheiro] "ftp://[servidor]/public_html/[pastaBase]/[slug]/index.html" --user "[usuario]:[senha do config]" --ftp-create-dirs` (palavra-passe lida do ficheiro via script — jamais mostrada). Se funcionar, ótimo: zero ação do utilizador. Se a rede da sandbox bloquear (timeout/recusa), passa SEM DRAMA para o Método 1 — não insistas em tentativas repetidas.

## Método 3 — Browser (último recurso)

Se os métodos 1 e 2 falharem (ex.: curl.exe ausente no Windows do utilizador): Gestor de Ficheiros do hPanel pelo Claude in Chrome — o UTILIZADOR faz o login dele (nunca peças a palavra-passe no chat), tu navegas, crias as pastas e fazes upload pela interface.

## Nota — macOS/Linux

O Método 1 (publicador automático — `instalar-publicador.bat`, `publicador-oculto.vbs`, `publicar-agora.ps1`) depende de ferramentas exclusivas do Windows (`schtasks`, `wscript`). Em macOS/Linux, usa o Método 2 (FTP direto) ou o Método 3 (browser). Existe um plano técnico documentado para um publicador automático equivalente em macOS via `launchd` — ver `docs/macos-publicador.md` e `references/publicar-agora.sh` (atualmente só em modo dry-run; a ativação real depende de aprovação humana futura).

## Verificação (obrigatória, após qualquer método)

1. Abre `https://[dominio]/[pastaBase]/[slug]/` e a capa `.../proposta.html` — confirma que carregam com o conteúdo certo.
2. **HTTPS obrigatório**: precisa de carregar com cadeado válido. A Hostinger emite certificados SSL gratuitos (Let's Encrypt) automaticamente para domínios ativos; se der erro de certificado: hPanel → **Sites** → seleciona o domínio → **SSL** → ativar/emitir o certificado (minutos). Enquanto o HTTPS não validar, a publicação NÃO está concluída — link `http://` NUNCA vai para o cliente.
3. Atualiza `leads.md` + dashboard com estado `publicado` e o URL.

## Teste de ligação do /setup

Publica `teste.html` simples ("Funcionou!") em `public_html/[pastaBase]/teste/index.html` pelo Método 2; se bloqueado, deixa já os scripts do Método 1 copiados na pasta, monta a fila com o teste e pede os 2 cliques — assim o utilizador aprende o fluxo logo no setup.
