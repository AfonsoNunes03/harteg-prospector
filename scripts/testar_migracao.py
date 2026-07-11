#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da migração de schema (harteg-prospector/skills/dashboard-leads/references/dashboard-server.py).

Corre local, sem rede, sem dependências. Cria bases de dados temporárias — nunca toca
em `prospector.db` real do utilizador. Uso: python3 scripts/testar_migracao.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import os
import shutil
import sqlite3
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'dashboard-leads', 'references', 'dashboard-server.py')

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


def carregar_modulo_em(pasta):
    """O módulo faz os.chdir(PASTA) e resolve DB como caminho relativo ao próprio
    ficheiro no import — por isso corremos sempre a partir de uma cópia local do
    script dentro da pasta temporária de teste, nunca da pasta real da skill."""
    destino = os.path.join(pasta, 'dashboard-server.py')
    shutil.copy2(SERVER_PY, destino)
    spec = importlib.util.spec_from_file_location('dbserver_%s' % os.path.basename(pasta), destino)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SCHEMA_V1 = '''CREATE TABLE leads(
    slug TEXT PRIMARY KEY, nome TEXT, nicho TEXT, cidade TEXT, nota REAL, avaliacoes INTEGER,
    email TEXT, telefone TEXT, whatsapp TEXT, siteAntigo TEXT, motivo TEXT,
    status TEXT DEFAULT 'novo', urlNova TEXT, dataProposta TEXT, valor REAL, obs TEXT,
    contratoStatus TEXT DEFAULT 'pendente', contratoEm TEXT, manutencao REAL, pago INTEGER DEFAULT 0,
    atualizado TEXT DEFAULT (datetime('now','localtime')))'''

with tempfile.TemporaryDirectory() as tmp:
    mod = carregar_modulo_em(tmp)

    # --- BD antiga (schema v1) com uma linha real ---
    c = sqlite3.connect(mod.DB)
    c.execute(SCHEMA_V1)
    c.execute("INSERT INTO leads(slug, nome, status) VALUES ('cliente-teste', 'Cliente Teste', 'novo')")
    c.commit(); c.close()

    antes = mod.colunas_existentes(sqlite3.connect(mod.DB))
    verifica('schema v1 simulado não tem as colunas do MVP1 ainda', 'opportunity_score' not in antes)

    conn1 = mod.conexao(); conn1.close()
    conn2 = mod.conexao(); conn2.close()  # idempotência: repetir não deve falhar nem duplicar nada

    depois = mod.colunas_existentes(sqlite3.connect(mod.DB))
    faltam = [col for col, _ in mod.COLUNAS_MVP1 if col not in depois]
    verifica('todas as colunas do MVP1 foram adicionadas', not faltam, str(faltam))

    row = sqlite3.connect(mod.DB).execute(
        "SELECT nome, status, created_at FROM leads WHERE slug='cliente-teste'").fetchone()
    verifica('a linha original foi preservada (nome/status)', row[0] == 'Cliente Teste' and row[1] == 'novo', str(row))
    verifica('created_at foi preenchido por backfill (não fica NULL)', bool(row[2]), str(row))

    backups = [f for f in os.listdir(tmp) if '.bak-' in f]
    verifica('exatamente 1 backup criado (só na migração real, não na 2a chamada idempotente)',
              len(backups) == 1, str(backups))

    versao = sqlite3.connect(mod.DB).execute('SELECT versao FROM schema_info').fetchone()[0]
    verifica('schema_info regista a versão correta', versao == mod.SCHEMA_VERSAO, str(versao))

    # --- Rollback: restaurar o backup devolve o schema v1 sem as colunas novas ---
    if backups:
        shutil.copy2(os.path.join(tmp, backups[0]), mod.DB)
        cols_restauradas = mod.colunas_existentes(sqlite3.connect(mod.DB))
        verifica('rollback: repor o backup remove as colunas do MVP1',
                  'opportunity_score' not in cols_restauradas)
        linha_restaurada = sqlite3.connect(mod.DB).execute(
            "SELECT nome FROM leads WHERE slug='cliente-teste'").fetchone()
        verifica('rollback: a linha original continua lá', linha_restaurada[0] == 'Cliente Teste')

with tempfile.TemporaryDirectory() as tmp:
    # --- BD nova (primeira instalação): nunca deve gerar backup (nada a preservar) ---
    mod = carregar_modulo_em(tmp)
    conn = mod.conexao(); conn.close()
    backups_novo = [f for f in os.listdir(tmp) if '.bak-' in f]
    verifica('BD nova (1a instalação) não gera backup', not backups_novo, str(backups_novo))
    cols_novo = mod.colunas_existentes(sqlite3.connect(mod.DB))
    faltam_novo = [col for col, _ in mod.COLUNAS_MVP1 if col not in cols_novo]
    verifica('BD nova já nasce com o schema completo', not faltam_novo, str(faltam_novo))

print('Testes de migração — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
