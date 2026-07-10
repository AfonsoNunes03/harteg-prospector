---
description: Gera o contrato de prestação de serviço do cliente que fechou negócio e deixa o rascunho no Gmail
argument-hint: "[nome do cliente]"
---

Gera o contrato de um cliente fechado seguindo a skill `contrato-servico`.

## Passos

1. Identifica o cliente por `$ARGUMENTS` ou lista os leads com estado `fechado`/`respondeu` da base de dados e pergunta qual.
2. Reúne os dados que o plugin JÁ tem: nome do cliente, cidade, valor fechado (base de dados), URL da página publicada, âmbito (página única redesenhada + publicação), dados do prestador (assinatura do `prospector-config.json`).
3. Antes de perguntar, LÊ as fontes: dados do prestador em `prospector-config.json` → campo `contratante` (o utilizador preenche na vista Definições do dashboard ou no /setup); dados do cliente nas colunas `docCliente`/`endCliente` da base de dados. Pergunta APENAS o que ainda faltar — e se o utilizador colar a mensagem do cliente com NIF/morada, extrai e guarda na base de dados (`docCliente`, `endCliente`) para não perguntar de novo. Confirma também: forma de pagamento, prazo de entrega e manutenção mensal (valor).
4. Gera as DUAS versões do contrato:
   - **HTML** (folha ao vivo do dashboard): a partir de `references/contrato-template.html` (substitui TODOS os `{{...}}`). Guarda em `sites/[slug]/contrato-[slug].html`.
   - **DOCX protegido** (o que vai para o cliente): monta um `dados.json` com as mesmas chaves + `MANUTENCAO`/`VALOR_MANUTENCAO` e corre `python3 references/gerar-docx.py dados.json sites/[slug]/contrato-[slug].docx` (skill `contrato-servico`; instala `python-docx` com `pip install python-docx --break-system-packages` se necessário). O documento sai SOMENTE LEITURA com regiões editáveis destacadas a amarelo — o cliente só consegue preencher NIF/morada (se faltarem), data e assinatura. Campos que já tiveres ficam fixos.
5. Cria o rascunho no Gmail via conector para o e-mail do cliente: assunto "Contrato de prestação de serviço — [serviço]", corpo curto e cordial (a skill tem o modelo) orientando: ler, preencher os campos destacados e devolver respondendo ao e-mail. TENTA anexar o `.docx` pelo conector (campo `attachments`, base64); se o conector recusar anexos, informa o caminho do ficheiro para o utilizador anexar manualmente antes de enviar.
6. Atualiza a base de dados/dashboard (skill `dashboard-leads`): `contratoStatus='enviado'`, `contratoEm=[data de hoje]`, `manutencao=[valor mensal, se contratada]`. Quando o utilizador disser que o cliente assinou, atualiza `contratoStatus='assinado'`; quando disser que recebeu o pagamento, `pago=1`. Estes campos alimentam as vistas Contratos e Financeiro do dashboard.

## Devolução assinada

Quando o cliente devolver o contrato preenchido/assinado, guarda o ficheiro como `sites/[slug]/contrato-[slug]-assinado.docx` (ou .pdf) na pasta e atualiza `contratoStatus='assinado'` — a vista Contratos do dashboard passa a ter o link.

## Regras

- O contrato é MINUTA BASE: o rodapé do template contém o aviso de revisão jurídica — nunca o remover.
- Valores, prazos e formas de pagamento vêm do utilizador/base de dados — nunca inventar.
- Se o config não tiver os dados completos do prestador, recolhe uma vez e guarda no `prospector-config.json` (campo `contratante`).
