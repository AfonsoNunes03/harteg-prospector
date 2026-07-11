#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corre todos os testes/validadores do Harteg Prospector, em sequência, sem dependências.

Uso: python3 scripts/executar_testes.py
Exit code 0 = tudo passou; 1 = pelo menos um script falhou.
"""
import subprocess
import sys
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    'validar-estrutura.py',
    'testar_scoring.py',
    'testar_portao.py',
    'testar_migracao.py',
    'testar_conteudo_mvp1.py',
    'testar_dedup.py',
    'testar_catalogos.py',
    'testar_conteudo_fase1.py',
    'testar_sites_pedido.py',
    'testar_conteudo_fase2.py',
]

falharam = []
for nome in SCRIPTS:
    caminho = os.path.join(RAIZ, nome)
    print('=' * 60)
    print('A correr: %s' % nome)
    print('=' * 60)
    r = subprocess.run([sys.executable, caminho])
    if r.returncode != 0:
        falharam.append(nome)
    print()

print('=' * 60)
if falharam:
    print('RESULTADO FINAL: FALHOU (%d/%d scripts com erro): %s' % (len(falharam), len(SCRIPTS), ', '.join(falharam)))
    sys.exit(1)
print('RESULTADO FINAL: OK (%d/%d scripts passaram)' % (len(SCRIPTS), len(SCRIPTS)))
