#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de conteúdo/contrato da Fase 2 — Geração de sites via Kanban, responsividade
e gestão de sites.

Mesmo espírito de testar_conteudo_fase1.py: verifica por grep estrutural que os
ficheiros que implementam a Fase 2 contêm de facto o que documentam (endpoints, funções,
modais, controlo de largura, ausência de diálogos nativos novos), complementando os
testes de lógica pura em testar_portao.py, testar_migracao.py e testar_sites_pedido.py.

Corre local, sem rede, sem dependências. Uso: python3 scripts/testar_conteudo_fase2.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(RAIZ, 'harteg-prospector')

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


def ler(*partes):
    caminho = os.path.join(PLUGIN, *partes)
    if not os.path.isfile(caminho):
        return None
    return open(caminho, encoding='utf-8').read()


def contem_todos(nome_teste, texto, termos):
    if texto is None:
        verifica(nome_teste, False, 'ficheiro não encontrado')
        return
    faltam = [t for t in termos if t not in texto]
    verifica(nome_teste, not faltam, 'faltam: %s' % faltam)


# --- portao_producao.py: novo ramo de autorização ---
portao_py = ler('skills', 'portao-producao', 'references', 'portao_producao.py')
verifica('portao_producao.py existe', portao_py is not None)
verifica('portao_producao.py: production_approved autoriza', portao_py and 'production_approved' in portao_py)

# --- dashboard-server.py: modelo de dados e endpoints da Fase 2 ---
server_py = ler('skills', 'dashboard-leads', 'references', 'dashboard-server.py')
verifica('dashboard-server.py existe', server_py is not None)
contem_todos('dashboard-server.py: novas colunas de aprovação em leads', server_py,
             ['production_approved', 'approval_source', 'approval_date', 'approval_notes', 'approved_by'])
contem_todos('dashboard-server.py: novas colunas de auditoria/responsividade em sites', server_py,
             ['accessibility_score', 'performance_score', 'audit_date', 'desktop_validated',
              'tablet_validated', 'mobile_validated', 'responsive_status', 'request_command', 'noindex_confirmed'])
contem_todos('dashboard-server.py: funções novas presentes', server_py,
             ['def criar_pedido_site', 'def registar_historico_site', 'def _avaliar_portao_seguro'])
contem_todos('dashboard-server.py: endpoints novos presentes', server_py,
             ["'/api/sites'", "'/api/sites/pedido'"])
verifica('dashboard-server.py: producao_autorizada calculado em GET /api/leads', 'producao_autorizada' in (server_py or ''))
verifica('dashboard-server.py: SCHEMA_VERSAO foi incrementado para 4', 'SCHEMA_VERSAO = 4' in (server_py or ''))
verifica('dashboard-server.py: tabela sites_historico_estado presente', 'sites_historico_estado' in (server_py or ''))
verifica('dashboard-server.py: import defensivo de portao_producao_mod', server_py and 'portao_producao_mod' in server_py)
verifica('dashboard-server.py: colunas_existentes aceita parâmetro de tabela (leads e sites)',
         server_py and "def colunas_existentes(c, tabela='leads')" in server_py)
verifica('dashboard-server.py: nunca cria pedido duplicado sem checar PENDING_GERACAO existente',
         server_py and "status='PENDING_GERACAO'" in server_py)

# --- commands: comandos referem a atualização da tabela sites ---
criar_site = ler('commands', 'criar-site.md')
verifica('criar-site.md: atualiza a tabela sites para GERADO', criar_site and "status='GERADO'" in criar_site)
verifica('criar-site.md: procura pedido PENDING_GERACAO existente antes de criar um novo', criar_site and 'PENDING_GERACAO' in criar_site)

redesenhar = ler('commands', 'redesenhar.md')
verifica('redesenhar.md: atualiza a tabela sites para GERADO', redesenhar and "status='GERADO'" in redesenhar)
verifica('redesenhar.md: guarda snapshot do site antigo (original_snapshot_path)', redesenhar and 'original_snapshot_path' in redesenhar)
verifica('redesenhar.md: menciona original-snapshot.html', redesenhar and 'original-snapshot.html' in redesenhar)

auditar = ler('commands', 'auditar-site.md')
verifica('auditar-site.md: grava performance_score/accessibility_score na tabela sites (antes calculados, nunca persistidos)',
         auditar and 'performance_score' in auditar and 'accessibility_score' in auditar and 'UPDATE sites' in auditar)

registar_chamada = ler('commands', 'registar-chamada.md')
verifica('registar-chamada.md: refere CLIENTE_AUTORIZOU_SITE', registar_chamada and 'CLIENTE_AUTORIZOU_SITE' in registar_chamada)
verifica('registar-chamada.md: grava production_approved', registar_chamada and 'production_approved' in registar_chamada)

cold_call = ler('skills', 'cold-call', 'SKILL.md')
contem_todos('cold-call/SKILL.md: os 5 novos call_status da Fase 2 (não os 7 pedidos — 2 reaproveitam enums existentes)',
             cold_call, ['CLIENTE_INTERESSADO', 'CLIENTE_AUTORIZOU_CONCEITO', 'CLIENTE_AUTORIZOU_DEMO',
                         'CLIENTE_AUTORIZOU_SITE', 'CLIENTE_PEDIU_ORCAMENTO'])
verifica('cold-call/SKILL.md: explica por que CLIENTE_PEDIU_EMAIL/CLIENTE_PEDIU_REUNIAO não foram adicionados',
         cold_call and 'PEDIU_EMAIL' in cold_call and 'INTERESSADO_EM_REUNIAO' in cold_call and 'CLIENTE_' in cold_call)
verifica('cold-call/SKILL.md: approval_source CALL vs MANUAL documentado', cold_call and "'CALL'" in cold_call and "'MANUAL'" in cold_call)

dashboard_skill = ler('skills', 'dashboard-leads', 'SKILL.md')
contem_todos('dashboard-leads/SKILL.md: documenta o schema v4 da Fase 2', dashboard_skill,
             ['Schema v4', 'sites_historico_estado', 'producao_autorizada', 'POST /api/sites/pedido'])

editor_visual = ler('skills', 'redesign-premium', 'references', 'editor-visual.md')
verifica('editor-visual.md existe', editor_visual is not None)
contem_todos('editor-visual.md: controlo de largura Desktop/Tablet/Mobile presente', editor_visual,
             ['pe-viewport', 'pe-dev-desktop', 'pe-dev-tablet', 'pe-dev-mobile'])
# '#pe-bar' aparece várias vezes no ficheiro (CSS, HTML, e a lista de remoção dentro do
# handler de exportação) — isola o handler de exportação (pe-export...addEventListener até
# ao fecho da função) antes de comparar a ordem, para não apanhar a primeira ocorrência
# errada (o seletor CSS, bem mais acima no ficheiro).
if editor_visual:
    handler_idx = editor_visual.find("getElementById('pe-export')")
    handler = editor_visual[handler_idx:] if handler_idx >= 0 else ''
    verifica('editor-visual.md: exportação desembrulha o pe-viewport antes de remover os nós do editor',
             handler and 0 <= handler.find('vpClone') < handler.find("['#pe-bar'"))
else:
    verifica('editor-visual.md: exportação desembrulha o pe-viewport antes de remover os nós do editor', False, 'ficheiro não encontrado')
verifica('editor-visual.md: nota de que só afeta gerações futuras', editor_visual and 'gerações futuras' in editor_visual)

comparador = ler('skills', 'redesign-premium', 'references', 'comparador-template.html')
verifica('comparador-template.html existe', comparador is not None)
contem_todos('comparador-template.html: snapshot + controlo de largura presentes', comparador,
             ['snapshot', 'pwTabsHTML', 'setPw', 'pw-frame'])

# --- dashboard-template.html: UI completa da Fase 2 ---
template = ler('skills', 'dashboard-leads', 'references', 'dashboard-template.html')
verifica('dashboard-template.html existe', template is not None)
contem_todos('dashboard-template.html: funções de geração/autorização/envio presentes', template,
             ['function botoesProducao', 'function abrirPedidoGeracao', 'function criarPedidoGeracao',
              'function abrirPedidoAuditoria', 'function abrirBloqueado', 'function abrirAutoriza',
              'function confirmarAutorizacao', 'function abrirEnvio', 'function marcarEnviado'])
contem_todos('dashboard-template.html: drawer de site (reaproveita #painel-lat) presente', template,
             ['function abrirPainelSite', 'function renderPainelSite', 'painelModo', 'function mudarEstadoSite',
              'function cancelarPedido'])
contem_todos('dashboard-template.html: sub-vistas do drawer (concluir/responsivo/auditoria) presentes', template,
             ['function renderPainelSiteConcluir', 'function renderPainelSiteResponsivo', 'function renderPainelSiteAuditoria'])
contem_todos('dashboard-template.html: bootstrap da tabela sites presente', template,
             ['function carregarSites', 'function recarregaSites', 'var sites='])
contem_todos('dashboard-template.html: vSites() fundido com leads antigos (compatibilidade)', template,
             ['function sitesUnificados', 'function mapearStatusLegado', '_legado'])
contem_todos('dashboard-template.html: controlo de largura desktop/tablet/mobile reutilizado', template,
             ['function previewWidthHTML', 'function setPreviewWidth', 'pw-frame'])
verifica('dashboard-template.html: os 4 modais novos (ids) estão presentes', template and all(
    ('id="%s-bg"' % nome) in template for nome in ('pedido', 'bloqueado', 'autoriza', 'envio')))
verifica('dashboard-template.html: cadeia de Escape conhece os 4 modais novos', template and all(
    ("fecharPedido();" in template or "fecharPedido()" in template) for _ in [None]) and (
    'fecharBloqueado' in template and 'fecharAutoriza' in template and 'fecharEnvio' in template))
# Baseline pré-Fase 2 (herdado da Fase 1): 1 alert() real + 1 prompt() real, cada um
# também citado no comentário do modal confirmar() — ver testar_conteudo_fase1.py.
# Este teste só garante que a Fase 2 não introduziu NENHUM alert()/prompt() novo.
verifica('dashboard-template.html: nenhum novo alert()/prompt() nativo foi introduzido pela Fase 2',
         template is not None and template.count('alert(') == 2 and template.count('prompt(') == 2,
         'alert(): %d, prompt(): %d' % ((template or '').count('alert('), (template or '').count('prompt(')))
verifica('dashboard-template.html: nunca envia automaticamente — usa mailto:/wa.me, nunca uma API de envio',
         template and 'mailto:' in template and 'wa.me' in template)
verifica('dashboard-template.html: usa navigator.clipboard para copiar (nunca document.execCommand)',
         template and 'navigator.clipboard' in template and 'execCommand' not in template)
verifica('dashboard-template.html: Preparar envio só liga quando responsive_status é PASSED',
         template and "responsive_status||'')==='PASSED'" in template.replace(' ', ''))

print('Testes de conteúdo da Fase 2 — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
