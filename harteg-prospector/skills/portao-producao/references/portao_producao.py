#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harteg Prospector — portão de produção (bloqueia /criar-site e /redesenhar sem autorização).

O opportunity_score e a outreach_strategy só RECOMENDAM — nunca autorizam
produção sozinhos. Este script é a única fonte de verdade sobre se um lead
pode avançar para produção de site completo, e porquê.

Uso:
  # avaliação direta (útil em testes, ou quando o chamador já tem o registo em mãos)
  python3 references/portao_producao.py '{"demo_approved": true, ...}'

  # lê o lead diretamente do prospector.db pelo slug
  python3 references/portao_producao.py --db /caminho/prospector.db --slug clinica-x

Devolve JSON em stdout: {"autorizado": bool, "motivo": str, "recomendacao": str|null}
Exit code 0 sempre (o bloqueio é comunicado no JSON, não por exit code — quem
chama decide o que fazer com a resposta).
"""
import json
import sqlite3
import sys

CAMPOS_GATE = [
    'slug', 'nome', 'demo_approved', 'concept_approved', 'interest_status',
    'outreach_strategy', 'human_approved', 'human_override', 'production_approved',
]

INTERESSES_QUE_AUTORIZAM = {'INTERESSADO_EM_DEMO', 'INTERESSADO_EM_CONCEITO'}


def avaliar_portao(d):
    """d: dict com (pelo menos) demo_approved, concept_approved, interest_status,
    outreach_strategy, human_approved, human_override, production_approved. Devolve
    dict de decisão."""
    nome = d.get('nome') or d.get('slug') or 'este lead'
    # bool(...) em vez de "is True": a SQLite guarda booleanos como INTEGER 0/1, não
    # como o tipo bool do Python — um lead lido de prospector.db teria sempre "1 is True"
    # == False e o portão bloquearia leads já aprovados. Nunca comparar com "is True" aqui.

    if bool(d.get('human_override')):
        return _autorizado('Override humano explícito registado para %s.' % nome)

    # Fase 2: autorização registada explicitamente após uma chamada (call_status
    # CLIENTE_AUTORIZOU_SITE) ou pelo modal "Autorizar produção" do dashboard — ver
    # skills/cold-call/SKILL.md e skills/dashboard-leads/SKILL.md.
    if bool(d.get('production_approved')):
        return _autorizado('Produção autorizada manualmente para %s.' % nome)

    if bool(d.get('demo_approved')):
        return _autorizado('Demo aprovada para %s.' % nome)

    if bool(d.get('concept_approved')):
        return _autorizado('Conceito aprovado para %s.' % nome)

    if d.get('interest_status') in INTERESSES_QUE_AUTORIZAM:
        return _autorizado('Interesse confirmado (%s) para %s.' % (d.get('interest_status'), nome))

    if d.get('outreach_strategy') == 'DEMO_FIRST' and bool(d.get('human_approved')):
        return _autorizado('Estratégia DEMO_FIRST aprovada por humano para %s.' % nome)

    return {
        'autorizado': False,
        'motivo': 'PRODUÇÃO BLOQUEADA — nenhuma condição de aprovação verificada para %s.' % nome,
        'recomendacao': '/preparar-chamada "%s" ou /criar-conceito "%s"' % (nome, nome),
    }


def _autorizado(motivo):
    return {'autorizado': True, 'motivo': motivo, 'recomendacao': None}


def ler_lead_db(caminho_db, slug):
    c = sqlite3.connect(caminho_db)
    c.row_factory = sqlite3.Row
    row = c.execute('SELECT * FROM leads WHERE slug=?', (slug,)).fetchone()
    c.close()
    if row is None:
        return None
    return dict(row)


def main():
    args = sys.argv[1:]
    if args and args[0] not in ('--db',):
        bruto = args[0] if args[0] != '-' else sys.stdin.read()
        try:
            dados = json.loads(bruto)
        except Exception as e:
            print(json.dumps({'erro': 'JSON inválido: %s' % e}, ensure_ascii=False))
            sys.exit(1)
        print(json.dumps(avaliar_portao(dados), ensure_ascii=False, indent=2))
        return

    caminho_db = None
    slug = None
    i = 0
    while i < len(args):
        if args[i] == '--db' and i + 1 < len(args):
            caminho_db = args[i + 1]
            i += 2
        elif args[i] == '--slug' and i + 1 < len(args):
            slug = args[i + 1]
            i += 2
        else:
            i += 1

    if not caminho_db or not slug:
        print(json.dumps({'erro': 'uso: portao_producao.py --db prospector.db --slug NOME-SLUG'}, ensure_ascii=False))
        sys.exit(1)

    lead = ler_lead_db(caminho_db, slug)
    if lead is None:
        print(json.dumps({
            'autorizado': False,
            'motivo': 'PRODUÇÃO BLOQUEADA — lead "%s" não encontrado em %s.' % (slug, caminho_db),
            'recomendacao': '/prospectar para recolher este lead primeiro',
        }, ensure_ascii=False, indent=2))
        return

    print(json.dumps(avaliar_portao(lead), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
