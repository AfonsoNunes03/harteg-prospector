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
    faltam_fase1 = [col for col, _ in mod.COLUNAS_FASE1 if col not in depois]
    verifica('todas as colunas da Fase 1 foram adicionadas (concelho/distrito/dedup)', not faltam_fase1, str(faltam_fase1))
    faltam_fase2_leads = [col for col, _ in mod.COLUNAS_FASE2_LEADS if col not in depois]
    verifica('todas as colunas da Fase 2 em leads foram adicionadas (production_approved/approval_*)',
              not faltam_fase2_leads, str(faltam_fase2_leads))

    depois_sites = mod.colunas_existentes(sqlite3.connect(mod.DB), 'sites')
    faltam_fase2_sites = [col for col, _ in mod.COLUNAS_FASE2_SITES if col not in depois_sites]
    verifica('todas as colunas da Fase 2 em sites foram adicionadas (auditoria/responsividade/request_command)',
              not faltam_fase2_sites, str(faltam_fase2_sites))

    row = sqlite3.connect(mod.DB).execute(
        "SELECT nome, status, created_at FROM leads WHERE slug='cliente-teste'").fetchone()
    verifica('a linha original foi preservada (nome/status)', row[0] == 'Cliente Teste' and row[1] == 'novo', str(row))
    verifica('created_at foi preenchido por backfill (não fica NULL)', bool(row[2]), str(row))

    backups = [f for f in os.listdir(tmp) if '.bak-' in f]
    verifica('exatamente 1 backup criado (só na migração real, não na 2a chamada idempotente, mesmo com até 4 migrações no mesmo arranque)',
              len(backups) == 1, str(backups))

    versao = sqlite3.connect(mod.DB).execute('SELECT versao FROM schema_info').fetchone()[0]
    verifica('schema_info regista a versão correta', versao == mod.SCHEMA_VERSAO, str(versao))
    verifica('SCHEMA_VERSAO da Fase 2 é 4', mod.SCHEMA_VERSAO == 4)

    tabelas = {r[0] for r in sqlite3.connect(mod.DB).execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    verifica('tabela sites foi criada', 'sites' in tabelas)
    verifica('tabela leads_revisao_duplicados foi criada', 'leads_revisao_duplicados' in tabelas)
    verifica('tabela sites_historico_estado foi criada', 'sites_historico_estado' in tabelas)

    # --- Índice único: impede um 2º pedido PENDING_GERACAO para o mesmo lead+origem,
    #     mas aceita um 2º registo não-pendente para o mesmo par (redesign histórico) ---
    conn_sites = sqlite3.connect(mod.DB)
    conn_sites.execute("INSERT INTO sites(lead_id, site_origin, status) VALUES ('cliente-teste','REDESIGN','PENDING_GERACAO')")
    try:
        conn_sites.execute("INSERT INTO sites(lead_id, site_origin, status) VALUES ('cliente-teste','REDESIGN','PENDING_GERACAO')")
        rejeitado = False
    except sqlite3.IntegrityError:
        rejeitado = True
    verifica('índice único parcial rejeita 2º pedido PENDING_GERACAO para o mesmo lead+origem', rejeitado)
    conn_sites.execute("INSERT INTO sites(lead_id, site_origin, status) VALUES ('cliente-teste','REDESIGN','PUBLICADO')")
    conn_sites.commit()
    n_sites = conn_sites.execute("SELECT COUNT(*) FROM sites WHERE lead_id='cliente-teste'").fetchone()[0]
    verifica('um 2º registo NÃO pendente para o mesmo lead+origem é aceite (histórico de redesigns)', n_sites == 2, str(n_sites))
    conn_sites.close()

    # --- google_place_id: único a nível de BD quando preenchido ---
    conn_pid = sqlite3.connect(mod.DB)
    conn_pid.execute("UPDATE leads SET google_place_id='ChIJ-1' WHERE slug='cliente-teste'")
    conn_pid.execute("INSERT INTO leads(slug, nome) VALUES ('outro-cliente', 'Outro')")
    try:
        conn_pid.execute("UPDATE leads SET google_place_id='ChIJ-1' WHERE slug='outro-cliente'")
        rejeitado_pid = False
    except sqlite3.IntegrityError:
        rejeitado_pid = True
    verifica('google_place_id é único a nível de BD quando preenchido', rejeitado_pid)
    conn_pid.close()

    # --- Rollback: restaurar o backup devolve o schema v1 sem as colunas novas ---
    if backups:
        shutil.copy2(os.path.join(tmp, backups[0]), mod.DB)
        cols_restauradas = mod.colunas_existentes(sqlite3.connect(mod.DB))
        verifica('rollback: repor o backup remove as colunas do MVP1',
                  'opportunity_score' not in cols_restauradas)
        verifica('rollback: repor o backup remove também as colunas da Fase 1 (backup é anterior às migrações)',
                  'concelho' not in cols_restauradas and 'google_place_id' not in cols_restauradas)
        verifica('rollback: repor o backup remove também as colunas da Fase 2 em leads',
                  'production_approved' not in cols_restauradas)
        tabelas_restauradas = {r[0] for r in sqlite3.connect(mod.DB).execute(
            "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        # A tabela `sites` (vazia) é criada ANTES do ponto de backup desde a Fase 2 —
        # colunas_existentes(c,'sites') precisa de a encontrar para decidir se há
        # migração de colunas Fase2 a fazer. Isto é seguro (tabela nova e vazia, nada
        # a perder) e diferente de sites_historico_estado/leads_revisao_duplicados,
        # que continuam a ser criadas DEPOIS do ponto de backup.
        verifica('rollback: tabela sites (vazia) existe no backup — criada antes do ponto de backup por desenho',
                  'sites' in tabelas_restauradas)
        cols_sites_restauradas = mod.colunas_existentes(sqlite3.connect(mod.DB), 'sites')
        verifica('rollback: tabela sites no backup NÃO tem as colunas da Fase 2 (essas ALTER correm depois do backup)',
                  'accessibility_score' not in cols_sites_restauradas and 'request_command' not in cols_sites_restauradas)
        verifica('rollback: tabela sites_historico_estado não existe no backup (criada depois do ponto de backup)',
                  'sites_historico_estado' not in tabelas_restauradas)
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
    faltam_novo_fase1 = [col for col, _ in mod.COLUNAS_FASE1 if col not in cols_novo]
    verifica('BD nova já nasce com as colunas da Fase 1', not faltam_novo_fase1, str(faltam_novo_fase1))
    faltam_novo_fase2_leads = [col for col, _ in mod.COLUNAS_FASE2_LEADS if col not in cols_novo]
    verifica('BD nova já nasce com as colunas da Fase 2 em leads', not faltam_novo_fase2_leads, str(faltam_novo_fase2_leads))
    cols_sites_novo = mod.colunas_existentes(sqlite3.connect(mod.DB), 'sites')
    faltam_novo_fase2_sites = [col for col, _ in mod.COLUNAS_FASE2_SITES if col not in cols_sites_novo]
    verifica('BD nova já nasce com as colunas da Fase 2 em sites', not faltam_novo_fase2_sites, str(faltam_novo_fase2_sites))
    tabelas_novo = {r[0] for r in sqlite3.connect(mod.DB).execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    verifica('BD nova já nasce com as tabelas sites, leads_revisao_duplicados e sites_historico_estado',
              {'sites', 'leads_revisao_duplicados', 'sites_historico_estado'} <= tabelas_novo, str(tabelas_novo))

print('Testes de migração — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
