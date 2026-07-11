---
description: Redesenha os sites dos leads com estética premium (lote de 5 ou mais)
argument-hint: "[URLs ou nomes dos leads] — opcional, usa os 5+ melhores de leads.md"
---

Redesenha as páginas dos leads seguindo a skill `redesign-premium`. É obrigatória — lê a skill ANTES de escrever qualquer HTML.

## Portão de produção (BLOQUEANTE — antes de qualquer seleção ou HTML)

Para CADA cliente candidato ao lote, verifica primeiro o portão de produção:

```bash
python3 "[caminho da skill portao-producao]/references/portao_producao.py" --db prospector.db --slug [slug]
```

Se `autorizado: false`, **não redesenhes esse cliente** — mostra exatamente:

```
PRODUÇÃO BLOQUEADA — [nome do cliente]: [motivo devolvido pelo script]
```

e a recomendação devolvida (`/preparar-chamada` ou `/criar-conceito`). Remove-o do lote e
continua com os restantes. Só avança para a extração/redesign os clientes com `autorizado: true`.

## Seleção dos clientes

1. Lê `prospector-config.json` e `prospector.db`/`leads.md` na pasta ligada.
2. Se `$ARGUMENTS` trouxer URLs ou nomes, usa-os. Senão, seleciona os leads com estado `novo` mais bem posicionados — **mínimo de 5 clientes por lote** (se houver menos de 5 leads novos autorizados pelo portão, usa os que houver e avisa que correr `/prospectar`/aprovar mais conceitos ou demos aumenta o lote).
3. Aplica o portão de produção acima a todos os candidatos ANTES de confirmar a lista.
4. Confirma a lista final (já filtrada pelo portão) com o utilizador antes de começar.

## Para cada cliente do lote

1. **Extração**: abre o site original no Claude in Chrome (a sandbox costuma bloquear fetch direto a esses domínios). Extrai TODO o conteúdo real: textos, serviços, formação/credenciais, morada, telefone/WhatsApp, e-mail, redes sociais, horários, paleta de cores e — OBRIGATÓRIO — os URLs reais do logótipo e das fotos (via JavaScript no browser: recolhe `img.currentSrc` de todas as imagens; se forem lazy-load, percorre a página até ao fim antes de recolher). Tira um screenshot do site original para referência.
2. **Redesign**: aplica a skill `redesign-premium` na íntegra. Regra de ouro: NADA inventado — é uma nova versão da página do cliente, não uma página nova. O logótipo original e as fotos originais DEVEM aparecer na página nova (se o cliente não tem site/logótipo, usa composição tipográfica — nunca inventes logótipo).
3. **Guardar** na pasta ligada, com o nome do cliente no ficheiro para fácil identificação:
   - `sites/[slug]/[slug].html` — a página final (ficheiro único, autónomo, responsivo)
   - `sites/[slug]/[slug]-editor.html` — a MESMA página com a camada de edição visual injetada antes de `</body>` (script completo em `references/editor-visual.md` da skill `redesign-premium`). Gera SEMPRE, sem esperar que o utilizador peça.
4. **Comparador (OBRIGATÓRIO — não é opcional)**: cria/atualiza `comparar.html` na RAIZ da pasta ligada usando o template pronto `references/comparador-template.html` da skill `redesign-premium`: copia o template, substitui `__CLIENTES__` pelo array JSON dos clientes (formato documentado no rodapé do próprio template). Se `comparar.html` já existir, LÊ o array atual e acrescenta os novos clientes no topo — nunca percas os antigos.
5. **Atualizar** o estado do lead em `leads.md` para `redesenhado` e o `dashboard.html` (skill `dashboard-leads`): `status: redesenhado`.

## Checklist de saída (bloqueante)

Antes de apresentar qualquer resultado ao utilizador, confirma que TODOS estes ficheiros existem — se faltar algum, gera-o agora:

- [ ] `sites/[slug]/[slug].html` para CADA cliente do lote
- [ ] `sites/[slug]/[slug]-editor.html` para CADA cliente do lote
- [ ] `comparar.html` na raiz, com separadores para TODOS os clientes do lote

Um redesign sem o editor ou sem o comparador é uma entrega incompleta — o utilizador usa o comparador na proposta e no conteúdo dele.

## Verificação do lote

Antes de terminar, para cada página criada: renderiza/revê o HTML procurando textos placeholder esquecidos, links quebrados, secções vazias e problemas de contraste. Todos os CTAs devem apontar para o WhatsApp ou contacto REAL do cliente.

## Saída (BLOQUEADA — segue exatamente este formato)

A entrega final ao utilizador DEVE conter, por esta ordem, sem exceção:

1. **Cartões de ficheiro apresentados no chat** (via ferramenta de apresentação de ficheiros): o `comparar.html` PRIMEIRO, depois a página e o editor de cada cliente. Se não apresentaste o cartão do `comparar.html`, a entrega está errada — apresenta antes de escrever qualquer resumo.
2. **Resumo de 1 linha por cliente** (o que melhorou).
3. **Confirmação do dashboard**: frase explícita "Dashboard atualizado: [N] leads com estado redesenhado" depois de atualizar a base de dados/dashboard conforme a skill `dashboard-leads` (se a pasta ainda não tem dashboard, CRIA-o agora pela skill — pasta nova nunca é desculpa para saltar este passo).
4. Orientação curta: `comparar.html` = antes/depois lado a lado · `[slug]-editor.html` = editar textos/imagens · próximo passo `/publicar`.

É PROIBIDO terminar a resposta sem os itens 1 e 3. Se algum ficheiro do checklist não existir, gera-o antes de responder.
