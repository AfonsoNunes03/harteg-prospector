# Harteg Prospector — publicação automática na Hostinger
# Manual: duplo clique no publicar-agora.bat (mostra janela)
# Automático: instalado pelo instalar-publicador.bat, corre a cada minuto escondido (-Auto)
param([switch]$Auto)
$ErrorActionPreference = "Stop"
$pasta = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $pasta
function Fim($code){ if(-not $Auto){ pause }; exit $code }
function Log($msg,$cor="Gray"){
  if($Auto){ Add-Content "publicador-log.txt" ("[" + (Get-Date -Format "dd/MM HH:mm:ss") + "] " + $msg) }
  else { Write-Host $msg -ForegroundColor $cor }
}
if (-not (Test-Path "fila-publicacao.txt")) { if(-not $Auto){ Log "Nada na fila - pede /publicar ao Claude primeiro." "Yellow" }; Fim 0 }
try { $cfg = Get-Content "prospector-config.json" -Raw -Encoding UTF8 | ConvertFrom-Json } catch { Log "ERRO: prospector-config.json nao encontrado/invalido." "Red"; Fim 1 }
$u = $cfg.hostinger.usuario; $p = $cfg.hostinger.senha; $srv = $cfg.hostinger.servidor
if (-not $u -or -not $p -or -not $srv) { Log "ERRO: preenche a ligacao Hostinger (dashboard > Definicoes) incluindo a palavra-passe." "Red"; Fim 1 }
$fila = Get-Content "fila-publicacao.txt" -Encoding UTF8 | Where-Object { $_ -match "\|" }
$ok = 0; $falha = 0
foreach ($linha in $fila) {
  $par = $linha -split "\|", 2
  $local = $par[0].Trim(); $remoto = $par[1].Trim()
  if (-not (Test-Path $local)) { Log ("SALTOU (nao existe): " + $local) "Yellow"; $falha++; continue }
  Log ("A publicar " + $local + " -> " + $remoto + " ...")
  & curl.exe -sS --connect-timeout 20 -T "$local" "ftp://$srv/$remoto" --user "${u}:${p}" --ftp-create-dirs
  if ($LASTEXITCODE -eq 0) { Log "  OK" "Green"; $ok++ } else { Log ("  FALHOU (codigo " + $LASTEXITCODE + ")") "Red"; $falha++ }
}
Log ("Concluido: " + $ok + " enviados, " + $falha + " falhas.") "Cyan"
if ($falha -eq 0 -and $ok -gt 0) {
  Rename-Item "fila-publicacao.txt" ("fila-publicada-" + (Get-Date -Format "yyyyMMdd-HHmm") + ".txt") -Force
  Log "Fila concluida. Avisa o Claude ('publiquei') para verificar os URLs." "Cyan"
}
Fim 0
