#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes dos catálogos de nicho/localidade (harteg-prospector/skills/dashboard-leads/references/dashboard-server.py).

Corre local, sem rede, sem dependências. Usa cópias temporárias dos ficheiros de
catálogo — nunca escreve nos ficheiros reais da skill. Uso: python3 scripts/testar_catalogos.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'dashboard-leads', 'references')
SERVER_PY = os.path.join(REFS, 'dashboard-server.py')
NICHOS_SEED_REAL = os.path.join(REFS, 'nichos-catalogo.json')
LOCALIDADES_SEED_REAL = os.path.join(REFS, 'localidades-catalogo.json')

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


def carregar_modulo_em(pasta):
    """dashboard-server.py resolve os caminhos dos catálogos como relativos à sua
    própria pasta — copiamos o script E os ficheiros de catálogo para uma pasta
    temporária para nunca escrever nos ficheiros reais da skill."""
    destino = os.path.join(pasta, 'dashboard-server.py')
    shutil.copy2(SERVER_PY, destino)
    shutil.copy2(NICHOS_SEED_REAL, os.path.join(pasta, 'nichos-catalogo.json'))
    shutil.copy2(LOCALIDADES_SEED_REAL, os.path.join(pasta, 'localidades-catalogo.json'))
    spec = importlib.util.spec_from_file_location('dbserver_%s' % os.path.basename(pasta), destino)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- Ficheiros semente reais: existem e são JSON válido ---
verifica('nichos-catalogo.json existe', os.path.isfile(NICHOS_SEED_REAL))
verifica('localidades-catalogo.json existe', os.path.isfile(LOCALIDADES_SEED_REAL))
nichos_semente = json.load(open(NICHOS_SEED_REAL, encoding='utf-8'))
localidades_semente = json.load(open(LOCALIDADES_SEED_REAL, encoding='utf-8'))

verifica('nichos-catalogo.json tem pelo menos 1 grupo', len(nichos_semente.get('grupos', [])) >= 1)
total_nichos = sum(len(g.get('nichos', [])) for g in nichos_semente.get('grupos', []))
verifica('nichos-catalogo.json tem uma quantidade substancial de nichos (catálogo amplo, não deve limitar a prospeção)',
         total_nichos >= 100, str(total_nichos))
# Alguns nomes de nicho aparecem verbatim em mais do que um grupo (ex.: "Catering"
# em Restauração e em Eventos) — isso é esperado no ficheiro semente; o merge por
# nome (case-insensitive) do carregar_catalogo_nichos() colapsa-os corretamente
# num só, por isso o total distinto é sempre <= total bruto de entradas.
nomes_distintos_semente = {n['nome'].strip().lower() for g in nichos_semente.get('grupos', []) for n in g.get('nichos', [])}

CORREDOR_ESPERADO = ['Tomar', 'Ferreira do Zêzere', 'Alvaiázere', 'Ansião', 'Pombal', 'Soure', 'Condeixa-a-Nova', 'Coimbra']
DISTRITOS_ESPERADOS = ['Santarém', 'Leiria', 'Coimbra', 'Aveiro']
verifica('corredor prioritário Tomar-Coimbra tem exatamente os 8 concelhos, por ordem',
         localidades_semente.get('corredor_prioritario') == CORREDOR_ESPERADO,
         str(localidades_semente.get('corredor_prioritario')))
verifica('distritos relevantes são exatamente os 4 esperados',
         localidades_semente.get('distritos_relevantes') == DISTRITOS_ESPERADOS,
         str(localidades_semente.get('distritos_relevantes')))
verifica('zona alargada tem localidades', len(localidades_semente.get('zona_alargada', [])) >= 5)

with tempfile.TemporaryDirectory() as tmp:
    mod = carregar_modulo_em(tmp)

    # --- Merge semente + overlay ainda vazio: catálogo = só a semente (por nome distinto) ---
    catalogo_nichos = mod.carregar_catalogo_nichos()
    verifica('carregar_catalogo_nichos: sem overlay, devolve um item por nome distinto da semente',
              len(catalogo_nichos) == len(nomes_distintos_semente),
              '%d != %d' % (len(catalogo_nichos), len(nomes_distintos_semente)))
    verifica('carregar_catalogo_nichos: todos com origem=catalogo antes de qualquer descoberta',
              all(n['origem'] == 'catalogo' for n in catalogo_nichos))
    verifica('nichos-catalogo.local.json ainda não existe (não criado até haver descoberta)',
              not os.path.exists(os.path.join(tmp, 'nichos-catalogo.local.json')))

    # --- Auto-append de um nicho genuinamente novo só mexe no overlay ---
    mod.atualizar_catalogo_nicho('Loja de Bicicletas Elétricas')
    verifica('atualizar_catalogo_nicho: cria o ficheiro .local.json',
              os.path.exists(os.path.join(tmp, 'nichos-catalogo.local.json')))
    catalogo_depois = mod.carregar_catalogo_nichos()
    verifica('atualizar_catalogo_nicho: o novo nicho aparece no catálogo combinado',
              any(n['nome'] == 'Loja de Bicicletas Elétricas' and n['origem'] == 'auto' for n in catalogo_depois))
    semente_intacta = json.load(open(os.path.join(tmp, 'nichos-catalogo.json'), encoding='utf-8'))
    verifica('atualizar_catalogo_nicho: a semente nunca é escrita pelo scraping',
              semente_intacta == nichos_semente)

    # --- Case-insensitive: nome já existente (variando maiúsculas) não duplica ---
    primeiro_nome = nichos_semente['grupos'][0]['nichos'][0]['nome']
    antes = len(mod.carregar_catalogo_nichos())
    mod.atualizar_catalogo_nicho(primeiro_nome.upper())
    depois = len(mod.carregar_catalogo_nichos())
    verifica('atualizar_catalogo_nicho: case-insensitive, não duplica nicho já existente',
              antes == depois, '%d -> %d' % (antes, depois))

    # --- Nome vazio/None não escreve nada ---
    mod.atualizar_catalogo_nicho('')
    mod.atualizar_catalogo_nicho(None)
    overlay_apos_vazio = json.load(open(os.path.join(tmp, 'nichos-catalogo.local.json'), encoding='utf-8'))
    verifica('atualizar_catalogo_nicho: nome vazio/None não é acrescentado',
              all(n['nome'] for n in overlay_apos_vazio.get('nichos', [])))

with tempfile.TemporaryDirectory() as tmp:
    mod = carregar_modulo_em(tmp)

    # --- Localidades: merge, auto-append, ordem ---
    catalogo_loc = mod.carregar_catalogo_localidades()
    verifica('carregar_catalogo_localidades: corredor completo', catalogo_loc['corredor'] == CORREDOR_ESPERADO)
    verifica('carregar_catalogo_localidades: sem overlay, "outras" está vazio', catalogo_loc['outras'] == [])

    mod.atualizar_catalogo_localidade('Anadia')
    verifica('atualizar_catalogo_localidade: cria o ficheiro .local.json',
              os.path.exists(os.path.join(tmp, 'localidades-catalogo.local.json')))
    catalogo_loc2 = mod.carregar_catalogo_localidades()
    verifica('atualizar_catalogo_localidade: nova localidade aparece em "outras"', 'Anadia' in catalogo_loc2['outras'])

    # --- Já conhecida (está no corredor) não é duplicada para "outras" ---
    mod.atualizar_catalogo_localidade('tomar')  # minúsculas, já no corredor
    catalogo_loc3 = mod.carregar_catalogo_localidades()
    verifica('atualizar_catalogo_localidade: localidade já no corredor (case-insensitive) não vai para "outras"',
              'tomar' not in [o.lower() for o in catalogo_loc3['outras']])

    # --- ordem_localidade: corredor antes de zona alargada antes do resto ---
    ordem_tomar = mod.ordem_localidade('Tomar', catalogo_loc3)
    ordem_coimbra = mod.ordem_localidade('Coimbra', catalogo_loc3)
    ordem_leiria = mod.ordem_localidade('Leiria', catalogo_loc3)  # zona alargada
    ordem_anadia = mod.ordem_localidade('Anadia', catalogo_loc3)  # descoberta automática (outras)
    verifica('ordem_localidade: Tomar (1º do corredor) vem antes de Coimbra (último do corredor)',
              ordem_tomar < ordem_coimbra, '%s vs %s' % (ordem_tomar, ordem_coimbra))
    verifica('ordem_localidade: corredor inteiro vem antes da zona alargada',
              ordem_coimbra < ordem_leiria, '%s vs %s' % (ordem_coimbra, ordem_leiria))
    verifica('ordem_localidade: zona alargada vem antes do resto (alfabético)',
              ordem_leiria < ordem_anadia, '%s vs %s' % (ordem_leiria, ordem_anadia))

print('Testes de catálogos — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
