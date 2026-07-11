#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de criar_pedido_site()/registar_historico_site() (Fase 2 — geração de sites
via Kanban), em harteg-prospector/skills/dashboard-leads/references/dashboard-server.py.

Corre local, sem rede, sem dependências, sem arrancar o servidor HTTP — chama as funções
Python diretamente contra uma base de dados temporária. Uso: python3 scripts/testar_sites_pedido.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'dashboard-leads', 'references', 'dashboard-server.py')
PORTAO_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'portao-producao', 'references', 'portao_producao.py')

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


def carregar_modulo_em(pasta):
    """dashboard-server.py importa portao_producao.py por um caminho relativo à sua
    própria pasta (skills/dashboard-leads/references/../../portao-producao/references/) —
    por isso, ao contrário de testar_migracao.py (que só testa leads/sites e pode copiar
    o script para uma pasta plana), aqui replicamos a mesma estrutura de pastas da skill
    real dentro do diretório temporário, para o import defensivo do portão não cair
    silenciosamente no fallback `portao=None` e mascarar os testes de autorização."""
    destino_dir = os.path.join(pasta, 'skills', 'dashboard-leads', 'references')
    os.makedirs(destino_dir, exist_ok=True)
    destino = os.path.join(destino_dir, 'dashboard-server.py')
    shutil.copy2(SERVER_PY, destino)
    portao_dir = os.path.join(pasta, 'skills', 'portao-producao', 'references')
    os.makedirs(portao_dir, exist_ok=True)
    shutil.copy2(PORTAO_PY, os.path.join(portao_dir, 'portao_producao.py'))
    spec = importlib.util.spec_from_file_location('dbserver_pedido_%s' % os.path.basename(pasta), destino)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def inserir_lead(conexao_db, **campos):
    base = {'slug': 'lead-teste', 'nome': 'Lead Teste', 'nicho': 'Dentistas', 'cidade': 'Tomar',
            'concelho': 'Tomar', 'email': 'geral@leadteste.pt', 'opportunity_type': 'SEM_SITE'}
    base.update(campos)
    colunas = list(base.keys())
    conexao_db.execute('INSERT INTO leads(%s) VALUES (%s)' % (','.join(colunas), ','.join('?' * len(colunas))),
                        [base[c] for c in colunas])
    conexao_db.commit()
    return base['slug']


with tempfile.TemporaryDirectory() as tmp:
    mod = carregar_modulo_em(tmp)

    # --- Dados mínimos em falta: bloqueia antes mesmo de chegar ao portão ---
    c = mod.conexao()
    inserir_lead(c, slug='sem-nicho', nicho=None, email=None, telefone=None, whatsapp=None)
    r = mod.criar_pedido_site(c, 'sem-nicho', 'NEW_SITE')
    verifica('dados mínimos em falta: ok=False', r['ok'] is False)
    verifica('dados mínimos em falta: motivo lista o que falta', 'nicho' in r['motivo'] and 'contacto' in r['motivo'])
    c.close()

    # --- Lead inexistente ---
    c = mod.conexao()
    r = mod.criar_pedido_site(c, 'nao-existe', 'NEW_SITE')
    verifica('lead inexistente: ok=False', r['ok'] is False)
    c.close()

    # --- Dados completos mas sem nenhuma condição de aprovação: bloqueado pelo portão ---
    c = mod.conexao()
    inserir_lead(c, slug='sem-aprovacao')
    r = mod.criar_pedido_site(c, 'sem-aprovacao', 'NEW_SITE')
    verifica('sem aprovação: ok=False (bloqueado pelo portão, não pelos dados mínimos)', r['ok'] is False)
    verifica('sem aprovação: motivo vem do portão (PRODUÇÃO BLOQUEADA)', 'PRODUÇÃO BLOQUEADA' in (r['motivo'] or ''))
    c.close()

    # --- Autorizado via production_approved (Fase 2) — caminho feliz NEW_SITE ---
    c = mod.conexao()
    inserir_lead(c, slug='clinica-autorizada', production_approved=1)
    r = mod.criar_pedido_site(c, 'clinica-autorizada', 'NEW_SITE')
    verifica('autorizado (production_approved): ok=True', r['ok'] is True, str(r))
    verifica('site criado com status PENDING_GERACAO', r.get('site', {}).get('status') == 'PENDING_GERACAO')
    verifica('request_command correto para NEW_SITE', r.get('site', {}).get('request_command') == '/criar-site clinica-autorizada')
    verifica('dados do lead foram denormalizados no site (niche/city)',
              r['site']['niche'] == 'Dentistas' and r['site']['city'] == 'Tomar')
    site_id_1 = r['site']['site_id']

    # --- Histórico: exatamente 1 linha, estado_anterior NULL ---
    historico = c.execute('SELECT estado_anterior, estado_novo, nota FROM sites_historico_estado WHERE site_id=?', (site_id_1,)).fetchall()
    verifica('exatamente 1 linha de histórico após criar_pedido_site', len(historico) == 1, str(historico))
    verifica('histórico: estado_anterior é NULL (pedido novo)', historico[0][0] is None)
    verifica('histórico: estado_novo é PENDING_GERACAO', historico[0][1] == 'PENDING_GERACAO')

    # --- Pedido duplicado (mesmo lead+origem, ainda PENDING_GERACAO): bloqueado com mensagem amigável, não IntegrityError ---
    r2 = mod.criar_pedido_site(c, 'clinica-autorizada', 'NEW_SITE')
    verifica('pedido duplicado (pendente): ok=False', r2['ok'] is False)
    verifica('pedido duplicado (pendente): motivo explica o porquê', 'pendente' in (r2['motivo'] or '').lower())

    # --- REDESIGN é uma origem distinta — não colide com o pedido NEW_SITE já pendente ---
    r3 = mod.criar_pedido_site(c, 'clinica-autorizada', 'REDESIGN')
    verifica('origem diferente (REDESIGN) não é bloqueada pelo pedido NEW_SITE existente', r3['ok'] is True, str(r3))
    verifica('request_command correto para REDESIGN', r3['site']['request_command'] == '/redesenhar clinica-autorizada')

    # --- Marca o NEW_SITE como GERADO; um site "ativo" (não pendente/cancelado/falhado)
    #     também bloqueia um novo pedido para o mesmo par lead+origem ---
    c.execute("UPDATE sites SET status='GERADO' WHERE site_id=?", (site_id_1,))
    c.commit()
    r4 = mod.criar_pedido_site(c, 'clinica-autorizada', 'NEW_SITE')
    verifica('site já GERADO bloqueia um novo pedido para o mesmo lead+origem', r4['ok'] is False)
    verifica('motivo do bloqueio menciona site já existente', 'existe um site' in (r4['motivo'] or '').lower())

    # --- Cancelar o site existente desbloqueia um novo pedido ---
    c.execute("UPDATE sites SET status='CANCELADO' WHERE site_id=?", (site_id_1,))
    c.commit()
    r5 = mod.criar_pedido_site(c, 'clinica-autorizada', 'NEW_SITE')
    verifica('depois de cancelar o site existente, um novo pedido é aceite', r5['ok'] is True, str(r5))
    c.close()

    # --- registar_historico_site: chamado isoladamente acrescenta uma linha ---
    c = mod.conexao()
    inserir_lead(c, slug='hist-isolado')
    r6 = mod.criar_pedido_site(c, 'hist-isolado', 'NEW_SITE')
    if r6['ok']:
        pass  # sem aprovação -> ok False; construir um site diretamente para testar o histórico em isolado
    site_id_manual = c.execute(
        "INSERT INTO sites(lead_id, site_origin, status) VALUES ('hist-isolado','NEW_SITE','GERADO')").lastrowid
    mod.registar_historico_site(c, site_id_manual, 'PENDING_GERACAO', 'GERADO', 'teste manual')
    c.commit()
    linhas = c.execute('SELECT estado_anterior, estado_novo, nota FROM sites_historico_estado WHERE site_id=?', (site_id_manual,)).fetchall()
    verifica('registar_historico_site grava exatamente a linha esperada', linhas == [('PENDING_GERACAO', 'GERADO', 'teste manual')], str(linhas))
    c.close()

print('Testes de criar_pedido_site / registar_historico_site — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
