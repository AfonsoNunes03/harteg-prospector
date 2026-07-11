#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do portão de produção (harteg-prospector/skills/portao-producao/references/portao_producao.py).

Corre local, sem rede, sem dependências. Uso: python3 scripts/testar_portao.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import os
import sqlite3
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTAO_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'portao-producao', 'references', 'portao_producao.py')

spec = importlib.util.spec_from_file_location('portao', PORTAO_PY)
portao = importlib.util.module_from_spec(spec)
spec.loader.exec_module(portao)

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


# --- Sem nenhuma condição de aprovação: bloqueado ---
r1 = portao.avaliar_portao({'nome': 'Clínica X'})
verifica('sem aprovação: autorizado = false', r1['autorizado'] is False)
verifica('sem aprovação: motivo começa por PRODUÇÃO BLOQUEADA', r1['motivo'].startswith('PRODUÇÃO BLOQUEADA'))
verifica('sem aprovação: recomendação sugere preparar-chamada ou criar-conceito',
         'preparar-chamada' in r1['recomendacao'] and 'criar-conceito' in r1['recomendacao'])

# --- demo_approved autoriza ---
verifica('demo_approved=true: autorizado', portao.avaliar_portao({'demo_approved': True})['autorizado'] is True)

# --- concept_approved autoriza ---
verifica('concept_approved=true: autorizado', portao.avaliar_portao({'concept_approved': True})['autorizado'] is True)

# --- interest_status favorável autoriza ---
for interesse in ('INTERESSADO_EM_DEMO', 'INTERESSADO_EM_CONCEITO'):
    verifica('interest_status=%s: autorizado' % interesse,
              portao.avaliar_portao({'interest_status': interesse})['autorizado'] is True)

# --- interest_status desfavorável NÃO autoriza ---
verifica('interest_status=SEM_INTERESSE: bloqueado',
          portao.avaliar_portao({'interest_status': 'SEM_INTERESSE'})['autorizado'] is False)

# --- DEMO_FIRST sozinho (sem aprovação humana) NÃO autoriza ---
verifica('outreach_strategy=DEMO_FIRST sem human_approved: bloqueado (score nunca autoriza sozinho)',
          portao.avaliar_portao({'outreach_strategy': 'DEMO_FIRST'})['autorizado'] is False)

# --- DEMO_FIRST + human_approved autoriza ---
verifica('outreach_strategy=DEMO_FIRST com human_approved=true: autorizado',
          portao.avaliar_portao({'outreach_strategy': 'DEMO_FIRST', 'human_approved': True})['autorizado'] is True)

# --- override humano autoriza sempre ---
verifica('human_override=true: autorizado mesmo sem mais nada',
          portao.avaliar_portao({'human_override': True})['autorizado'] is True)

# --- Fase 2: production_approved autoriza (via chamada CLIENTE_AUTORIZOU_SITE ou modal "Autorizar produção") ---
verifica('production_approved=True (bool): autorizado',
          portao.avaliar_portao({'production_approved': True})['autorizado'] is True)
verifica('production_approved=1 (int, formato SQLite): autorizado',
          portao.avaliar_portao({'production_approved': 1})['autorizado'] is True)
verifica('production_approved=0: continua bloqueado (não é um "sempre true")',
          portao.avaliar_portao({'production_approved': 0})['autorizado'] is False)
verifica('production_approved=True autoriza independentemente de outros campos hostis',
          portao.avaliar_portao({'production_approved': True, 'interest_status': 'SEM_INTERESSE',
                                  'outreach_strategy': 'HUMAN_REVIEW'})['autorizado'] is True)
verifica('production_approved ausente (lead antigo, coluna nova): não quebra, só não autoriza sozinho',
          portao.avaliar_portao({'nome': 'Lead Antigo'})['autorizado'] is False)

# --- opportunity_score alto sozinho, sem mais nada, NUNCA autoriza (regra de ouro) ---
verifica('opportunity_score alto sozinho não é um campo considerado pelo portão (só outreach_strategy+human_approved contam)',
          portao.avaliar_portao({'opportunity_score': 100})['autorizado'] is False)

# --- leitura via base de dados (slug existente e slug inexistente) ---
with tempfile.TemporaryDirectory() as tmp:
    db_path = os.path.join(tmp, 'prospector.db')
    c = sqlite3.connect(db_path)
    c.execute('CREATE TABLE leads(slug TEXT PRIMARY KEY, nome TEXT, demo_approved INTEGER)')
    c.execute("INSERT INTO leads(slug, nome, demo_approved) VALUES ('clinica-y', 'Clinica Y', 1)")
    c.commit(); c.close()

    lead = portao.ler_lead_db(db_path, 'clinica-y')
    verifica('ler_lead_db devolve o registo correto', lead is not None and lead['nome'] == 'Clinica Y')
    verifica('lead lido da BD com demo_approved=1: autorizado', portao.avaliar_portao(lead)['autorizado'] is True)

    inexistente = portao.ler_lead_db(db_path, 'nao-existe')
    verifica('ler_lead_db devolve None para slug inexistente', inexistente is None)

print('Testes do portão de produção — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
