#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de conteúdo/contrato da Fase 1 — Fundação multinicho + multilocalidade (Tomar-Coimbra).

Mesmo espírito de testar_conteudo_mvp1.py: o plugin é baseado em instruções
(commands/skills em markdown) — este script verifica por grep estrutural que os
ficheiros que implementam a Fase 1 contêm de facto o que documentam (dropdowns,
dedup, campos novos, terminologia portuguesa), complementando os testes de lógica
pura em testar_dedup.py, testar_catalogos.py e testar_migracao.py.

Corre local, sem rede, sem dependências. Uso: python3 scripts/testar_conteudo_fase1.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import os
import re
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


# --- Skill de deduplicação existe e está documentada ---
dedup_skill = ler('skills', 'deduplicacao-leads', 'SKILL.md')
verifica('skills/deduplicacao-leads/SKILL.md existe', dedup_skill is not None)
contem_todos('deduplicacao-leads: os 4 resultados algorítmicos documentados', dedup_skill,
             ['NOVO', 'DUPLICADO_EXATO', 'DUPLICADO_PROVAVEL', 'NECESSITA_REVISAO'])
verifica('deduplicacao-leads: nunca calcula PERFIL_SECUNDARIO/FILIAL_REAL automaticamente',
         dedup_skill and 'nunca são calculad' in dedup_skill.lower())

dedup_py = ler('skills', 'deduplicacao-leads', 'references', 'dedup.py')
verifica('skills/deduplicacao-leads/references/dedup.py existe', dedup_py is not None)
contem_todos('dedup.py: as funções públicas principais existem', dedup_py,
             ['def verificar_duplicado', 'def avaliar_via_db', 'def normalizar_dominio',
              'def normalizar_telefone', 'def normalizar_email', 'def similaridade'])

# --- prospeccao-maps e prospectar.md referem a deduplicação ---
prosp_maps = ler('skills', 'prospeccao-maps', 'SKILL.md')
verifica('prospeccao-maps: refere a skill deduplicacao-leads',
         prosp_maps and 'deduplicacao-leads' in prosp_maps)
verifica('prospeccao-maps: recolhe morada (alimenta a regra 6 do dedup)',
         prosp_maps and 'morada' in prosp_maps.lower())
verifica('prospeccao-maps: recolhe google_place_id',
         prosp_maps and 'google_place_id' in prosp_maps)

prospectar = ler('commands', 'prospectar.md')
verifica('prospectar.md: chama dedup.py antes de gravar cada lead',
         prospectar and 'dedup.py' in prospectar)
verifica('prospectar.md: refere a skill deduplicacao-leads',
         prospectar and 'deduplicacao-leads' in prospectar)

# --- dashboard-server.py: modelo de dados e endpoints da Fase 1 ---
server_py = ler('skills', 'dashboard-leads', 'references', 'dashboard-server.py')
verifica('dashboard-server.py existe', server_py is not None)
contem_todos('dashboard-server.py: novas colunas de localidade/dedup presentes', server_py,
             ['concelho', 'distrito', 'google_place_id', 'dominio_normalizado',
              'telefone_normalizado', 'whatsapp_normalizado', 'email_normalizado'])
contem_todos('dashboard-server.py: tabelas novas presentes', server_py, ['sites', 'leads_revisao_duplicados'])
contem_todos('dashboard-server.py: endpoints novos presentes', server_py, ['/api/nichos', '/api/localidades'])
verifica('dashboard-server.py: SCHEMA_VERSAO foi incrementado para (pelo menos) 3 pela Fase 1 '
         '(fases seguintes podem bumpar mais — o valor exato de cada fase é verificado no teste de conteúdo dessa fase)',
         server_py and re.search(r'SCHEMA_VERSAO\s*=\s*(\d+)', server_py) and int(re.search(r'SCHEMA_VERSAO\s*=\s*(\d+)', server_py).group(1)) >= 3)
verifica('dashboard-server.py: site_origin aceita NEW_SITE/REDESIGN/CONCEPT (comentário no schema)',
         server_py and all(v in server_py for v in ('NEW_SITE', 'REDESIGN', 'CONCEPT')))
verifica('dashboard-server.py: índice único de google_place_id existe',
         server_py and 'idx_leads_place_id' in server_py)
verifica('dashboard-server.py: índice único de pedido pendente por lead+origem existe',
         server_py and 'idx_sites_lead_origin_pending' in server_py)

# --- Ficheiros de catálogo existem ---
verifica('nichos-catalogo.json existe', os.path.isfile(
    os.path.join(PLUGIN, 'skills', 'dashboard-leads', 'references', 'nichos-catalogo.json')))
verifica('localidades-catalogo.json existe', os.path.isfile(
    os.path.join(PLUGIN, 'skills', 'dashboard-leads', 'references', 'localidades-catalogo.json')))

# --- Dashboard: dropdowns dinâmicos e novos campos no modal ---
template = ler('skills', 'dashboard-leads', 'references', 'dashboard-template.html')
verifica('dashboard-template.html existe', template is not None)
contem_todos('dashboard-template.html: funções de filtro dinâmico presentes', template,
             ['function nichoDropdownHTML', 'function localidadeDropdownHTML',
              'function aplicaFiltrosNichoLocalidade', 'function limparFiltros',
              'function carregarCatalogos'])
verifica('dashboard-template.html: vPipeline() usa aplicaFiltrosNichoLocalidade',
         template and 'aplicaFiltrosNichoLocalidade(aplicaPipeFiltro(fil()))' in template)
# Isola o corpo de vSites() (até à próxima "function " ao nível de topo) para confirmar
# que a chamada está DENTRO da função, não só algures no ficheiro. Desde a Fase 2,
# vSites() filtra a fusão sites+legado, não mais fil().filter(...) diretamente — ver
# testar_conteudo_fase2.py para a forma exata atual.
if template:
    vsites_idx = template.find('function vSites(')
    vsites_fim = template.find('\nfunction ', vsites_idx + 1) if vsites_idx >= 0 else -1
    corpo_vsites = template[vsites_idx:vsites_fim] if vsites_idx >= 0 else ''
    verifica('dashboard-template.html: vSites() usa aplicaFiltrosNichoLocalidade',
             'aplicaFiltrosNichoLocalidade' in corpo_vsites, corpo_vsites[:80])
else:
    verifica('dashboard-template.html: vSites() usa aplicaFiltrosNichoLocalidade', False, 'ficheiro não encontrado')
verifica('dashboard-template.html: modal de edição tem campo Concelho', template and 'm-concelho' in template)
verifica('dashboard-template.html: modal de edição tem campo Distrito', template and 'm-distrito' in template)
# Baseline pré-Fase 1: 1 chamada real a alert() (printDoc) + 1 chamada real a
# prompt() (escolherConcluido) — cada uma soma +1 por também aparecer citada no
# comentário do modal `confirmar()` ("substitui confirm()/alert()/prompt() nativos").
# Ambas são débito conhecido de antes desta entrega (ver SKILL, secção 18 do
# briefing é trabalho de Fase 2) — este teste só garante que a Fase 1 não
# introduziu NENHUMA chamada nova.
verifica('dashboard-template.html: nenhum novo alert()/prompt() nativo foi introduzido pela Fase 1',
         template is not None and template.count('alert(') == 2 and template.count('prompt(') == 2,
         'alert(): %d, prompt(): %d' % ((template or '').count('alert('), (template or '').count('prompt(')))

# --- Terminologia portuguesa: os novos rótulos usam Concelho/Distrito, nunca "Estado"
#     para localização (o ficheiro já usa legitimamente "Estado" para o status do
#     pipeline no modal — por isso o teste é dirigido à marcação nova, não um grep global) ---
if template:
    linha_concelho_distrito = re.search(r'<label>Concelho</label>.*?<label>Distrito</label>', template, re.S)
    verifica('marcação nova de concelho/distrito existe e está rotulada em português', bool(linha_concelho_distrito))

print('Testes de conteúdo da Fase 1 — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
