---
name: proposta-email
description: Esta skill deve ser usada ao escrever e enviar a proposta comercial por e-mail para um lead prospetado — e-mail de apresentação da nova versão do site, com rapport e sem preço. Aciona quando o utilizador disser "enviar proposta", "e-mail para o cliente", "mandar o site ao cliente" ou correr /proposta ou /followup.
---

# Proposta por e-mail

O e-mail NÃO vende — desperta curiosidade e prova trabalho feito. O fecho (preço, âmbito, reunião) acontece na resposta. Um e-mail que parece de vendedor morre no spam; um e-mail que parece de alguém que já trabalhou de graça para o destinatário é aberto e respondido.

## Princípios

1. **Rapport primeiro.** Abrir com elogio ESPECÍFICO e verificável: a nota no Google, uma avaliação real citada, uma credencial do site. Nunca elogio genérico.
2. **A dor sem ofensa.** Apontar 1-2 defeitos objetivos do site atual como oportunidade ("reparei que no telemóvel o site fica difícil de ler"), nunca como crítica ao profissional.
3. **A prova antes do pedido.** O trabalho JÁ está feito e no ar. O link é a proposta.
4. **Zero preço.** Preço só na conversa que a resposta abre.
5. **Zero pressão.** Sem urgência falsa, sem "últimas vagas". Um único CTA: dar uma olhada e responder o que achou.
6. **Curto.** 120-180 palavras. Um profissional ocupado não lê e-mail longo de um desconhecido.

## Estrutura

- **Assunto**: pergunta pessoal e específica, ≤ 60 carateres, sem cara de marketing. Ex.: `Dra. [Nome], posso mostrar-lhe uma coisa sobre o seu site?` ou `Preparei algo para a [Clínica X]`.
- **Parágrafo 1**: quem encontrou + elogio específico (avaliações/credencial).
- **Parágrafo 2**: observação sobre o site atual (1-2 pontos objetivos).
- **Parágrafo 3**: "preparei uma nova versão, já no ar" + O ÚNICO LINK do e-mail: a página-capa (`.../proposta.html`), que mostra antes e depois lado a lado. Se a capa não existir, ligar diretamente à página nova.
- **Parágrafo 4**: CTA — abrir também no telemóvel, responder com a impressão.
- **Assinatura**: nome, apresentação e WhatsApp do config (assinatura completa humaniza e reduz suspeita).

## Checklist anti-spam (BLOQUEANTE — correr antes de criar o rascunho)

Revê o e-mail pronto contra CADA item; se falhar em qualquer um, reescreve antes de criar o rascunho:

- [ ] **1 link só** (a página-capa). Dois links no máximo se incluir o site antigo — nunca mais do que isso.
- [ ] **Sem encurtador de URL** (bit.ly e afins = spam praticamente garantido). O link é o domínio real, com `https://`.
- [ ] **Link como âncora HTML com texto visível limpo.** O Gmail envolve TODO o link num redirect próprio (`google.com/url?q=...`) ao guardar — não há como impedir isso, e em corpo de texto simples esse envolvimento fica VISÍVEL, o que parece esquema. Por isso o rascunho é criado com corpo HTML e o link como âncora: `<a href="https://[dominio]/[pastaBase]/[slug]/proposta.html">https://[dominio]/[pastaBase]/[slug]/proposta.html</a>` — texto visível = o URL limpo montado a partir do config (nunca copiado de outro e-mail). O redirect do Google fica só no href invisível, como em qualquer e-mail do Gmail. Depois de criar, confirma o rascunho: o texto visível deve começar em `https://[domínio do config]`.
- [ ] **Domínio limpo e humano.** Se o domínio do config for um subdomínio técnico/temporário (cheio de números), PARA antes de enviar qualquer proposta: um link assim parece esquema e mata a confiança que a capa constrói. Orienta o utilizador a ativar o domínio próprio (verificar se está incluído no plano da Hostinger, ou registo em dns.pt para domínios `.pt`) e a atualizar o campo `dominio` nas Definições do dashboard. A proposta só sai com domínio apresentável.
- [ ] **Sem palavras-gatilho**: grátis, promoção, imperdível, oferta, desconto, clique aqui, 100%, garantido, urgente.
- [ ] **Sem MAIÚSCULAS no assunto, sem "!!", sem emoji** no assunto.
- [ ] **Texto simples** — corpo HTML minimalista (só parágrafos e a âncora do link; zero cores, botões, imagens ou anexos) (anexo de desconhecido aumenta a pontuação de spam E o medo de abrir; a capa no link substitui a pré-visualização).
- [ ] **Assunto ≤ 60 carateres**, formulado como pergunta ou frase pessoal com o nome do negócio.
- [ ] **Primeira linha 100% personalizada** (nome + facto real das avaliações) — filtros de spam e humanos reconhecem template genérico.
- [ ] **Remetente = conta Gmail pessoal ativa do utilizador** (já tem SPF/DKIM da Google). Nunca sugerir envio em massa: os envios são 1 a 1, poucos por dia — padrão humano.

## Aprovação humana obrigatória

Esta skill nunca cria rascunhos nem envia e-mails por iniciativa própria. É sempre o comando (`/proposta` ou `/followup`) que apresenta o conteúdo completo (destinatário, assunto, corpo) no chat e espera a confirmação explícita `PROPOR` antes de qualquer ação no Gmail. Nunca inferir essa confirmação a partir do pedido inicial do utilizador, e nunca tratar múltiplos leads como um lote silencioso — o lote inteiro é sempre mostrado antes de qualquer aprovação.

## Envio

- Modo **rascunho** (padrão): criar via conector do Gmail (`create_draft`) com destinatário, assunto e corpo prontos, só depois da aprovação acima. Avisar o utilizador para rever antes de enviar — criar o rascunho não envia o e-mail.
- Modo **enviar direto**: mesmo assim, só depois da aprovação `PROPOR`. Se o conector não suportar envio, abrir o Gmail web via Claude in Chrome, ou criar o rascunho e avisar.
- Nunca enviar para lead sem e-mail confirmado; nesses casos, sugerir contacto via WhatsApp com a mesma mensagem adaptada.
- Nunca afirmar, no e-mail ou em qualquer texto gerado, que o lead deu consentimento prévio ou solicitou o contacto — é sempre abordagem fria.

## Página-capa (o que o cliente vê ao clicar)

O link do e-mail leva à página-capa gerada no `/publicar` (template em `references/capa-proposta-template.html`): nome do cliente no topo, antes/depois lado a lado e a assinatura do utilizador. Existe para dar credibilidade ao clique — o cliente vê o próprio negócio, não um link estranho. Exigências: servida em `https://`, personalizada com dados reais, sem pedido de nenhum dado pessoal.

## Depois do envio

Registar na base de dados/`leads.md` (estado + data) e no dashboard. As respostas são verificadas pelo comando `/respostas` (Gmail via conector) — sugerir ao utilizador agendar a verificação diária. Follow-up pelo `/followup` após 3+ dias úteis sem resposta (1 único follow-up por lead: curto, gentil, "conseguiste ver a página?").
