# Política de Segurança

## Âmbito

O Harteg Prospector é um plugin para Claude Code / Claude Cowork, composto por instruções para agentes de IA (`commands/`, `skills/`), templates estáticos e um pequeno conjunto de scripts locais (Python, PowerShell/Batch/VBScript). Não existe um serviço alojado, API pública ou base de dados centralizada — todos os dados (configuração, leads, sites gerados) ficam no computador de quem utiliza o plugin.

## Como reportar uma vulnerabilidade

Se encontrares uma vulnerabilidade de segurança (por exemplo: exposição de credenciais, injeção de comandos, escrita fora do diretório esperado, ou qualquer forma de um agente de IA executar uma ação destrutiva ou irreversível sem aprovação humana explícita):

1. **Não abras uma issue pública** com detalhes de exploração.
2. Contacta diretamente o mantenedor do repositório (Afonso Nunes / HARTEG) através do GitHub, descrevendo o problema, os passos para reproduzir e o impacto potencial.
3. Não incluas dados reais de clientes, credenciais ou capturas de ecrã com informação sensível no relato — descreve o problema de forma abstrata sempre que possível.

## O que está fora do âmbito

- Vulnerabilidades em serviços de terceiros usados pelo plugin (Google Maps, Gmail, Google Drive, Hostinger) — reporta-as diretamente a esses serviços.
- Configurações locais inseguras feitas pelo próprio utilizador (ex.: partilhar `prospector-config.json` com terceiros, desativar o `.gitignore`).

## Práticas de segurança já aplicadas

- A palavra-passe de hospedagem nunca é escrita no chat, nunca é exibida em saídas, logs ou comandos mostrados ao utilizador, e vive apenas em `prospector-config.json`, no computador do utilizador.
- `/publicar` exige confirmação humana explícita (`PUBLICAR`) antes de qualquer publicação real, com pré-visualização do destino e dos ficheiros — nunca a palavra-passe.
- `/proposta` e `/followup` exigem confirmação humana explícita (`PROPOR`) antes de criar rascunhos ou enviar e-mails, mostrando sempre o conteúdo completo primeiro.
- `.gitignore` protege credenciais e dados de clientes de serem acidentalmente submetidos ao controlo de versões.
- `gerar-docx.py` valida todos os inputs antes de gerar documentos, evitando exposição de stacktraces.

## Limitações conhecidas (ver auditoria interna)

- Não existe ainda um ficheiro `LICENSE` — a posição de licenciamento do projeto está em avaliação.
- A palavra-passe de FTP é passada como argumento de linha de comando ao `curl.exe` no publicador Windows, o que a torna potencialmente visível a outros processos locais na mesma máquina.
- Não existe backup/rollback automático antes de sobrescrever ficheiros já publicados.
- O publicador automático atual depende de `schtasks`/`.bat`/`.vbs`/`.ps1` (Windows) — não existe ainda um equivalente para macOS/Linux (ver plano em `docs/macos-publicador.md`).
