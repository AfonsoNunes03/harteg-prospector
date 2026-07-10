# Changelog

Todas as alterações relevantes deste projeto são documentadas neste ficheiro.

O formato segue, de forma livre, o espírito de [Keep a Changelog](https://keepachangelog.com/pt-PT/1.0.0/).

## [Não lançado]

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
