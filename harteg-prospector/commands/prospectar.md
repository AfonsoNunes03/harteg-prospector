---
description: Procura no Google Maps negócios bem avaliados com sites fracos e gera a lista de leads
argument-hint: "[nicho] [cidade] — opcional, usa os padrões do config"
---

Prospeta leads qualificados seguindo a skill `prospeccao-maps`.

## Preparação

1. Lê `prospector-config.json` na pasta ligada. Se não existir, orienta a correr `/setup` primeiro.
2. Determina nicho e cidade: usa os argumentos `$ARGUMENTS` se indicados; senão, pergunta ao utilizador qual dos nichos padrão do config usar (e confirma a cidade). O utilizador pode SEMPRE trocar nicho e cidade na hora — nunca fiques preso aos padrões.
3. Lê `leads.md` na pasta ligada (se existir) para saber quais profissionais já foram avaliados — estes devem ser EXCLUÍDOS da nova procura.

## Execução

Usa as ferramentas do Claude in Chrome (carrega via ToolSearch se necessário) para abrir o Google Maps e executar o fluxo completo descrito na skill `prospeccao-maps`:

- Procurar "[nicho] em [cidade]"
- Avaliar até 25 estabelecimentos ou até atingir o número de leads qualificados do config (padrão 10), o que vier primeiro
- Critério de ouro: nota alta (≥ 4.7) + muitas avaliações (≥ 40) + site ATIVO mas fraco + e-mail público. Os três eliminatórios: sem site (ou site fora do ar/diretório de terceiros) → passa à frente; site bom → passa à frente; sem e-mail → passa à frente. Regista sempre os descartados com o motivo e continua a procurar até bater a meta
- Para cada candidato, abre o site numa nova aba e avalia a qualidade seguindo os critérios da skill
- Recolhe: nome, nota, nº de avaliações, telefone, **WhatsApp em formato 351número** (link wa.me no site ou telemóvel do perfil do Maps — ver skill), e-mail, URL do site e o motivo objetivo pelo qual o site é fraco

## Saída — Google Sheets + dashboard + cópia local

1. **Google Sheets**: guarda os leads numa FOLHA DE CÁLCULO DO GOOGLE via conector do Google Drive — `create_file` com `contentMimeType: text/csv` e o CSV como `textContent` (a conversão automática cria uma folha nativa do Sheets). Título: `Leads Prospector — [nicho] [cidade]`. Colunas: #, Nome, Nota, Avaliações, E-mail, Telefone, Site atual, Motivo, Situação (Qualificado/Descartado + motivo), Estado, URL nova. Inclui TODOS os avaliados (qualificados E descartados), ordenados por potencial (melhor nota + pior site primeiro). Devolve o link da folha ao utilizador.
2. **Cópia local**: mantém `leads.md` na pasta ligada como cópia de trabalho (o conector do Drive não edita células — os estados `novo → redesenhado → publicado → proposta enviada` são atualizados no leads.md local, e a folha do Google é regenerada com os dados acumulados no final de cada comando que muda o estado). Em rondas novas, soma os leads novos aos antigos numa única folha, nunca dupliques um cliente já avaliado.
3. **Dashboard**: cria/atualiza `dashboard.html` na raiz da pasta ligada seguindo a skill `dashboard-leads` (template + merge do JSON incorporado) — leads novos entram com `status: novo`, descartados com `status: descartado`.

A entrega final DEVE incluir a confirmação explícita "Dashboard atualizado: [N] leads" (criando o dashboard pela skill `dashboard-leads` se a pasta não tiver um — obrigatório, nunca saltes este passo). Mostra a tabela ao utilizador com o link da folha e do `dashboard.html`, e sugere o próximo passo: `/redesenhar` para os 5+ melhores leads.
