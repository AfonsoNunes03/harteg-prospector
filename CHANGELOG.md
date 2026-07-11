# Changelog

Todas as alterações relevantes deste projeto são documentadas neste ficheiro.

O formato segue, de forma livre, o espírito de [Keep a Changelog](https://keepachangelog.com/pt-PT/1.0.0/).

## [1.1.0]

### Pipeline multinicho, multilocalidade e geração de sites via Kanban

Evolução do Pipeline e da página Sites para um sistema multinicho e multilocalidade, com
prioridade inicial no corredor Tomar–Coimbra, deduplicação de leads, e um fluxo completo de
geração/redesign de sites a partir do Kanban — sempre com aprovação humana e execução manual
dos comandos no Claude Code (o dashboard nunca invoca o Claude Code diretamente).

#### Adicionado
- Pipeline multinicho: catálogo dinâmico de nichos (14 grupos, `nichos-catalogo.json`), com descoberta automática de novos nichos durante a prospeção.
- Multilocalidade com prioridade Tomar–Coimbra: corredor prioritário (Tomar, Ferreira do Zêzere, Alvaiázere, Ansião, Pombal, Soure, Condeixa-a-Nova, Coimbra), zona alargada e distritos relevantes (`localidades-catalogo.json`).
- Filtros dinâmicos por nicho, concelho/cidade e distrito no Pipeline e na página Sites, com contagem de leads por opção.
- Skill `deduplicacao-leads`: deteção por Google Place ID, domínio, telefone, WhatsApp, e-mail, nome+morada (fusão automática) e nome+concelho/similaridade de nome (fila de revisão humana, `leads_revisao_duplicados`).
- Autorização de produção após chamada: `production_approved`, `approval_source`, `approval_date`, `approval_notes`, `approved_by` — novo resultado de chamada `CLIENTE_AUTORIZOU_SITE` (skill `cold-call`) que desbloqueia diretamente a produção.
- Botão "Gerar site" (leads `SEM_SITE`) e "Redesenhar site" (leads `SITE_FRACO`) no Kanban, com pedido persistente (`status = PENDING_GERACAO`, tabela `sites`) e o comando exato (`/criar-site`/`/redesenhar`) pronto a copiar.
- Proteção contra pedidos duplicados: um único pedido pendente por lead+origem (índice único a nível de base de dados) e bloqueio de um novo pedido enquanto existir um site ativo para o mesmo par.
- Ligação bidirecional entre leads e sites (`lead_id`/`site_id`), com histórico completo de transições de estado (`sites_historico_estado`).
- Página Sites reescrita: gerada a partir da tabela `sites`, com badges CRIADO DE RAIZ/REDESIGN/CONCEITO, e compatível com leads antigos que ainda não têm linha `sites`.
- Editor com pré-visualização Desktop/Tablet/Mobile — só altera a largura, nunca o conteúdo, e o ficheiro exportado nunca leva o controlo de largura.
- Comparador com suporte a snapshot persistido do site antigo (`original-snapshot.html`) e o mesmo controlo de largura Desktop/Tablet/Mobile.
- Persistência de auditoria (`seo_score`, `aeo_score`, `geo_score`, `factuality_score`, `accessibility_score`, `performance_score`, `audit_status`, `audit_date`) na tabela `sites` — os dois últimos eram calculados por `/auditar-site` mas nunca tinham onde ficar gravados antes desta versão.
- Checklist de validação responsiva manual (`desktop_validated`/`tablet_validated`/`mobile_validated`, notas por dispositivo, `responsive_status`), nos breakpoints 1440/1280 (desktop), 1024/768 (tablet) e 430/390/360 (mobile) — ver `docs/teste-manual-fase2-responsivo.md`.
- "Preparar envio": só liga quando a responsividade está `PASSED`; mostra link/estado de auditoria/responsividade, confirmação de noindex/nofollow, e mensagens de e-mail/WhatsApp sugeridas — nunca envia automaticamente.

#### Segurança
- A produção continua sujeita a aprovação humana explícita — `production_approved` é mais uma via de autorização do portão de produção (`portao_producao.py`), nunca o substitui.
- A publicação continua sujeita a aprovação humana — nada nesta versão altera o portão de `/publicar`.
- E-mails e mensagens de WhatsApp de "Preparar envio" nunca são enviados automaticamente — só abrem uma janela de composição (`mailto:`/`wa.me`).
- O servidor Python do dashboard nunca invoca o Claude Code diretamente — `/criar-site`, `/redesenhar` e `/auditar-site` continuam a ser executados manualmente pelo utilizador.
- O site antigo de um redesign nunca é editado — só o snapshot persistido e a nova versão.
- `DEMO_PRONTA` e "Preparar envio" exigem `responsive_status = PASSED` antes de ficarem disponíveis.
- Nenhum modal novo usa `alert()`/`confirm()`/`prompt()` nativos — todos seguem o padrão de modal customizado já existente no dashboard.

#### Corrigido ou melhorado
- Compatibilidade com leads e sites anteriores a estas versões: campos novos são sempre `NULL`/opcionais, sem quebrar dados existentes; a página Sites funde, só para exibição, leads antigos com estado de site mas sem linha `sites`.
- Migrações da base de dados (schema v3 e v4) continuam a fazer um único backup automático (`.bak-AAAAMMDDHHMMSS`) mesmo com várias colunas/tabelas novas na mesma execução.
- Scoring e estados do pipeline inalterados — as novas colunas de aprovação/responsividade/auditoria são aditivas.
- Experiência do Kanban: `estadoDetalhado()` e os filtros existentes continuam a funcionar exatamente como antes, com os novos botões de geração adicionados sem substituir nada.

### MVP Comercial 1 — prospeção sem site, scoring, cold calls, rondas, conceito e portão de produção

Evolução do plugin de "só sites com site fraco" para um ciclo comercial completo: encontrar
negócios sem website (deixam de ser descartados automaticamente), classificar, pontuar
com um score explicável e determinístico, qualificar por chamada antes de produzir
qualquer site, e só criar/redesenhar depois de aprovação humana explícita.

- **Adicionado**: classificação de leads (`SEM_SITE`, `SITE_FRACO`, `SITE_RAZOAVEL`, `SITE_BOM`, `INATIVO`, `DADOS_INSUFICIENTES`, `DIRETORIO_TERCEIROS`, `DUPLICADO`) na skill `prospeccao-maps`.
- **Adicionado**: skill `scoring-oportunidade` com motor determinístico (`references/scoring.py`, sem dependências) — score 0-100, breakdown explicável, estratégia recomendada (`CALL_FIRST`/`CONCEITO_FIRST`/`DEMO_FIRST`/`HUMAN_REVIEW`).
- **Adicionado**: skill `portao-producao` (`references/portao_producao.py`) — bloqueia `/criar-site` e `/redesenhar` sem aprovação humana explícita (demo/conceito aprovados, interesse confirmado, ou override humano). O score/estratégia **nunca** autorizam produção sozinhos.
- **Adicionado**: comandos `/preparar-chamada`, `/registar-chamada` (skill `cold-call`), `/selecionar-ronda`, `/relatorio-ronda` (skill `rondas-comerciais`), `/criar-conceito` (skill `conceito-rapido`), `/aprovar-conceito`, `/aprovar-demo`, `/criar-site`, `/auditar-site`.
- **Adicionado**: skill `seo-aeo-geo` (checklist SEO/AEO/GEO + ficha de entidade GEO), integrada em `redesign-premium`, `/criar-site` e `/auditar-site`.
- **Adicionado**: `/prospectar` passa a aceitar `--todos` (padrão), `--sem-site`, `--site-fraco`.
- **Alterado**: `/redesenhar` passa a verificar o portão de produção por cliente antes de gerar qualquer HTML.
- **Alterado**: schema do `prospector.db` estendido (migração idempotente via `ALTER TABLE ADD COLUMN`, backup automático `.bak-AAAAMMDDHHMMSS` antes da 1ª alteração, `schema_info.versao`) com os campos de classificação, scoring, chamadas, rondas, conceito/demo, features (CRM/chatbot planeados) e auditoria. Ver `dashboard-leads/SKILL.md`.
- **Alterado**: dashboard (Visão geral, Pipeline, Clientes, Sites) com novas métricas, filtros e colunas — sidebar/paleta/tipografia preservadas, sem redesign.
- **Adicionado**: `docs/arquitetura-crm-chatbot-futura.md` (planeamento, não implementado) e `docs/privacidade-rgpd.md`.
- **Adicionado**: testes (`scripts/testar_scoring.py`, `testar_portao.py`, `testar_migracao.py`, `testar_conteudo_mvp1.py`, `executar_testes.py`) e `validar-estrutura.py` atualizado com os novos comandos/skills.
- **Não implementado nesta fase** (documentado como plano futuro, propositadamente): CRM de produção entregue ao cliente, chatbot de IA real, autenticação multi-tenant, faturação, deploy automático real, publicação/envio automáticos.

### Correções de segurança e robustez

Correções de segurança e robustez identificadas numa auditoria técnica interna, aplicadas localmente antes de qualquer publicação:

### Corrigido
- Referências erradas ao username GitHub (`afonsonunes` → `AfonsoNunes03`) no `README.md`, no README interno e no `manual.html`; o comando de instalação documentado estava incorreto.
- `dashboard-server.py` passa a ler, apenas para leitura (sem migrar nem sobrescrever), configurações antigas que ainda usem a chave `hostgator`, avisando o utilizador para correr `/setup` de novo.
- `gerar-docx.py` valida agora ficheiro de entrada, JSON e campos obrigatórios antes de gerar o contrato, evitando stacktraces e devolvendo exit code 1 em caso de erro.

### Adicionado
- Nota de proveniência no `README.md`, README interno e `manual.html`, reconhecendo que este projeto é uma adaptação do "Prospector de Sites" de Helio Arreche / ArrecheNeto.
- `.gitignore` a proteger credenciais (`prospector-config.json`, `.env*`, chaves/certificados) e dados de clientes gerados localmente (`prospector.db`, `leads.md`, `sites/`, contratos `.docx`, filas de publicação, logs).
- Portão de aprovação humana explícita antes de `/publicar` (resposta `PUBLICAR`) e antes de `/proposta`/`/followup` (resposta `PROPOR`), com pré-visualização do conteúdo/destino e proibição de inferir confirmação a partir do pedido inicial.
- Ficheiros de manutenção: `CHANGELOG.md`, `SECURITY.md`, `.editorconfig`, `.gitattributes`.
- Script de validação estrutural do repositório (`scripts/validar-estrutura.py`).
- Documentação (não executada) de um plano de publicador automático para macOS/Linux via `launchd`, alternativo ao publicador Windows atual.

### Segurança
- Ver `SECURITY.md` para o processo de reporte de vulnerabilidades.

## [1.0.0]

Rebrand do projeto original "Prospector de Sites" (Helio Arreche / ArrecheNeto) para **Harteg Prospector**, mantido pela HARTEG:

- Renomeação do plugin, autor e pasta principal (`prospector-de-sites` → `harteg-prospector`).
- Tradução integral de português do Brasil para português europeu.
- Adaptação da hospedagem de HostGator para Hostinger (skill `deploy-hostgator` → `deploy-hostinger`, cPanel → hPanel, fluxo de SSL).
- Adaptação do enquadramento fiscal e de contacto do contexto brasileiro para o português: CPF/CNPJ → NIF, R$ → €, WhatsApp `+55` → `+351`, `UF` → `distrito`.

Esta versão não inclui ainda um ficheiro `LICENSE` — a posição de licenciamento do projeto está em avaliação (ver nota de proveniência no `README.md`).
