# Changelog

Todas as alterações relevantes deste projeto são documentadas neste ficheiro.

O formato segue, de forma livre, o espírito de [Keep a Changelog](https://keepachangelog.com/pt-PT/1.0.0/).

## [Não lançado]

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
