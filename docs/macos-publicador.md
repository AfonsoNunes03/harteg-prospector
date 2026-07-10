# Plano técnico — publicador automático para macOS/Linux

Este documento é **só planeamento**. Nada aqui foi instalado, agendado ou
executado em segundo plano. Nenhum LaunchAgent foi carregado, nenhuma tarefa
foi criada no sistema, nenhuma permissão foi pedida.

## Como funciona hoje (Windows)

O publicador automático atual (`skills/deploy-hostinger/references/`) depende de:

- `instalar-publicador.bat` — regista uma tarefa no Agendador de Tarefas do Windows (`schtasks /Create ... /SC MINUTE /MO 1`) que corre a cada minuto.
- `publicador-oculto.vbs` — invocado pela tarefa, corre o PowerShell sem abrir janela.
- `publicar-agora.ps1` — lê `fila-publicacao.txt` e `prospector-config.json` (bloco `hostinger`), e envia cada ficheiro por FTP com `curl.exe`.

Todos os três dependem de ferramentas exclusivas do Windows (`schtasks`, `wscript`, `powershell.exe` no modo usado). Não correm em macOS nem Linux.

## Proposta para macOS/Linux

### Porque `launchd` e não `cron`

O macOS tem o `cron` disponível, mas está desencorajado pela Apple desde há vários anos a favor do `launchd` (os `LaunchAgents`), que é o mecanismo nativo, mais fiável em reinícios/suspensões, e o que a Apple espera que ferramentas de terceiros usem. Um `LaunchAgent` com `StartInterval` de 60 segundos é o equivalente direto ao `schtasks /SC MINUTE /MO 1` do Windows.

### Ficheiros propostos (ainda não criados como agente ativo)

1. **`publicar-agora.sh`** — script bash, equivalente ao `publicar-agora.ps1`: lê a mesma `fila-publicacao.txt` e o mesmo `prospector-config.json` (bloco `hostinger`), usa `curl` (já vem instalado no macOS) para o FTP. **Entregue nesta fase em modo dry-run apenas** — ver `skills/deploy-hostinger/references/publicar-agora.sh` (mostra o que enviaria, nunca publica de facto). A capacidade de publicar de verdade fica para uma fase futura, só depois de aprovação humana explícita.
2. **`com.harteg.prospector.publicador.plist.example`** — exemplo de definição de `LaunchAgent` (ver `skills/deploy-hostinger/references/`), com `StartInterval` de 60 segundos a chamar o `publicar-agora.sh`. É um **ficheiro de exemplo**, com a extensão `.example` propositadamente — não está em `~/Library/LaunchAgents` e não foi carregado com `launchctl`.

### O que seria necessário fazer, numa fase futura aprovada, para ativar

Nenhum destes passos foi executado. Ficam aqui só para referência do que a ativação implicaria:

1. Copiar `com.harteg.prospector.publicador.plist.example` para `~/Library/LaunchAgents/com.harteg.prospector.publicador.plist` (sem a extensão `.example`).
2. Ajustar o caminho absoluto do script dentro do `.plist` (`launchd` exige caminhos absolutos, não relativos).
3. Correr `launchctl load ~/Library/LaunchAgents/com.harteg.prospector.publicador.plist`.
4. Confirmar com `launchctl list | grep harteg` que o agente está carregado.
5. Nessa altura — e só nessa altura — o `publicar-agora.sh` teria de deixar de estar limitado a dry-run e passar a publicar de facto, o que é uma alteração de código separada, também sujeita a aprovação.
6. Testar primeiro com uma fila de teste (ex.: `teste.html`) antes de qualquer cliente real.
7. Documentar como desinstalar: `launchctl unload ~/Library/LaunchAgents/com.harteg.prospector.publicador.plist && rm ~/Library/LaunchAgents/com.harteg.prospector.publicador.plist`.

## Diferenças e riscos a considerar (vs. Windows)

- **Gatekeeper/permissões**: o macOS pode pedir autorização (Ficheiros e Pastas, ou Acesso Total ao Disco) consoante a pasta ligada esteja fora dos locais "confiáveis" por definição (Desktop, Documents, Downloads). Isto não existe no fluxo Windows atual.
- **Scripts não assinados**: correr `.sh` via `launchd` normalmente não aciona o Gatekeeper do mesmo modo que aplicações `.app`, mas convém validar caso a caso.
- **`curl` e FTP**: o `curl` do macOS é o mesmo binário em espírito que o `curl.exe` do Windows — o comando usado no `.ps1` é diretamente portável para bash.
- **Ambiente com sandbox/Cowork**: tal como no Windows, o publicador deve correr na máquina do utilizador, não na sandbox do Cowork (que não alcança FTP).
- **Sem equivalente a "duplo clique para instalar"**: em macOS, carregar um `LaunchAgent` normalmente passa pelo Terminal (`launchctl load`), não por um duplo clique — a experiência de instalação "amigável" que existe no Windows (`instalar-publicador.bat`) precisaria de um pequeno instalador `.command` equivalente, também por aprovar numa fase futura.

## Estado desta entrega

- ✅ Documentado o plano técnico (este ficheiro).
- ✅ Script `publicar-agora.sh` criado, mas **limitado a dry-run** — nunca publica.
- ✅ Ficheiro `.plist.example` criado como referência — **não instalado, não carregado**.
- ⛔ Nenhum LaunchAgent foi criado no sistema.
- ⛔ Nenhuma tarefa agendada foi criada.
- ⛔ Nenhuma permissão foi pedida.
- ⛔ Nada foi publicado.
- ⛔ Nenhum processo em segundo plano foi iniciado.

A ativação real fica dependente de aprovação explícita numa fase posterior.
