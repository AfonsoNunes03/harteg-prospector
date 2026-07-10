#!/usr/bin/env bash
# Harteg Prospector — publicador para macOS/Linux (DRY-RUN APENAS nesta versão)
#
# Este script NUNCA publica de facto. Lê a mesma fila-publicacao.txt e o
# mesmo prospector-config.json (bloco "hostinger") que o publicador Windows
# (publicar-agora.ps1), e mostra exatamente o que enviaria — sem chamar
# curl, sem tocar na rede, sem ler a palavra-passe para fora do ficheiro.
#
# A capacidade de publicar de verdade está intencionalmente por implementar:
# ver docs/macos-publicador.md para o plano de ativação, que depende de
# aprovação humana explícita numa fase futura.
#
# Uso: ./publicar-agora.sh   (corre sempre em modo dry-run)
set -euo pipefail
cd "$(dirname "$0")"

FILA="fila-publicacao.txt"
CONFIG="prospector-config.json"

if [ ! -f "$FILA" ]; then
  echo "Nada na fila - pede /publicar ao Claude primeiro."
  exit 0
fi

if [ ! -f "$CONFIG" ]; then
  echo "ERRO: prospector-config.json não encontrado." >&2
  exit 1
fi

# Lê só os campos não sensíveis, para confirmar que a ligação está
# configurada — a palavra-passe nunca é lida nem impressa por este script.
SERVIDOR=$(python3 -c "
import json, sys
try:
    cfg = json.load(open('$CONFIG', encoding='utf-8'))
except Exception:
    sys.exit(1)
hg = cfg.get('hostinger') or cfg.get('hostgator') or {}
print(hg.get('servidor') or '')
" 2>/dev/null || true)

if [ -z "$SERVIDOR" ]; then
  echo "ERRO: preenche a ligação Hostinger (dashboard > Definições) antes de continuar." >&2
  exit 1
fi

echo "[DRY-RUN] Servidor configurado: $SERVIDOR"
echo "[DRY-RUN] Este script NÃO vai publicar nada — apenas mostra o que faria."
echo

total=0
while IFS='|' read -r local remoto; do
  [ -z "${local:-}" ] && continue
  local="$(echo "$local" | xargs)"
  remoto="$(echo "$remoto" | xargs)"
  total=$((total + 1))
  if [ -f "$local" ]; then
    echo "[DRY-RUN] enviaria: $local -> ftp://$SERVIDOR/$remoto"
  else
    echo "[DRY-RUN] SALTARIA (ficheiro não existe): $local"
  fi
done < "$FILA"

echo
echo "[DRY-RUN] Concluído: $total entrada(s) na fila analisada(s). Nada foi publicado."
