#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da deduplicação de leads (harteg-prospector/skills/deduplicacao-leads/references/dedup.py).

Corre local, sem rede, sem dependências. Cria bases de dados temporárias — nunca toca
em prospector.db real do utilizador. Uso: python3 scripts/testar_dedup.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import os
import sqlite3
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEDUP_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'deduplicacao-leads', 'references', 'dedup.py')

spec = importlib.util.spec_from_file_location('dedup', DEDUP_PY)
dedup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dedup)

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


# --- Normalizadores ---
verifica('normalizar_texto: minúsculas + sem acentos', dedup.normalizar_texto('Clínica Dentária') == 'clinica dentaria')
verifica('normalizar_texto: colapsa espaços/pontuação', dedup.normalizar_texto('  Rua   das,, Flores!! ') == 'rua das flores')
verifica('normalizar_texto: vazio para None', dedup.normalizar_texto(None) == '')
verifica('normalizar_dominio: remove protocolo e www', dedup.normalizar_dominio('https://www.ClinicaX.pt/contactos') == 'clinicax.pt')
verifica('normalizar_dominio: remove barra final', dedup.normalizar_dominio('http://clinicax.pt/') == 'clinicax.pt')
verifica('normalizar_dominio: vazio para None', dedup.normalizar_dominio(None) == '')
verifica('normalizar_telefone: só dígitos + prefixo 351', dedup.normalizar_telefone('912 345 678') == '351912345678')
verifica('normalizar_telefone: mantém 351 já presente', dedup.normalizar_telefone('+351 912345678') == '351912345678')
verifica('normalizar_telefone: 00351 vira 351', dedup.normalizar_telefone('00351912345678') == '351912345678')
verifica('normalizar_email: minúsculas + trim', dedup.normalizar_email(' Geral@ClinicaX.PT ') == 'geral@clinicax.pt')
verifica('similaridade: strings iguais = 1.0', dedup.similaridade('Clínica X', 'clinica x') == 1.0)
verifica('similaridade: strings diferentes < 1.0', dedup.similaridade('Clínica X', 'Restaurante Y') < 1.0)


def base_temporaria():
    tmp = tempfile.TemporaryDirectory()
    db_path = os.path.join(tmp.name, 'prospector.db')
    c = sqlite3.connect(db_path)
    c.execute('''CREATE TABLE leads(
        slug TEXT PRIMARY KEY, nome TEXT, morada TEXT, concelho TEXT, cidade TEXT,
        google_place_id TEXT, siteAntigo TEXT, current_website_url TEXT, dominio_normalizado TEXT,
        telefone TEXT, telefone_normalizado TEXT, whatsapp TEXT, whatsapp_normalizado TEXT,
        email TEXT, email_normalizado TEXT)''')
    c.execute("""INSERT INTO leads VALUES (
        'clinica-x','Clínica X','Rua das Flores 12','Tomar','Tomar','ChIJ-place-x',
        NULL,'https://clinicax.pt',NULL,
        '912345678',NULL,'351912345678',NULL,
        'geral@clinicax.pt',NULL)""")
    c.commit()
    return tmp, c


# --- Regra 1: Google Place ID ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'google_place_id': 'ChIJ-place-x'}, c)
verifica('regra 1 (place_id): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
verifica('regra 1: regra correta', r['regra'] == 'google_place_id')
verifica('regra 1: match_slug correto', r['match_slug'] == 'clinica-x')
tmp.cleanup()

# --- Regra 2: domínio (via siteAntigo/current_website_url normalizados na hora) ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'dominio': 'https://www.clinicax.pt/marcacoes'}, c)
verifica('regra 2 (domínio): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
verifica('regra 2: regra correta', r['regra'] == 'dominio')
tmp.cleanup()

# --- Regra 3: telefone ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'telefone': '912 345 678'}, c)
verifica('regra 3 (telefone): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
tmp.cleanup()

# --- Regra 4: whatsapp (só na coluna *_normalizado desta vez, não no bruto) ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'whatsapp': '351912345678'}, c)
verifica('regra 4 (whatsapp): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
tmp.cleanup()

# --- Regra 5: e-mail ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'email': 'Geral@ClinicaX.pt'}, c)
verifica('regra 5 (email): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
tmp.cleanup()

# --- Regra 6: nome + morada ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'nome': 'Clínica X', 'morada': 'Rua das Flores, 12'}, c)
verifica('regra 6 (nome+morada): DUPLICADO_EXATO', r['resultado'] == 'DUPLICADO_EXATO', str(r))
tmp.cleanup()

# --- Regra 7: nome + concelho, sem morada a bater ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'nome': 'Clínica X', 'concelho': 'Tomar'}, c)
verifica('regra 7 (nome+concelho): DUPLICADO_PROVAVEL (nunca auto-merge)', r['resultado'] == 'DUPLICADO_PROVAVEL', str(r))
tmp.cleanup()

# --- Regra 8: similaridade de nome no mesmo concelho ---
# 'Clinica Xx' ~ 0.947 de 'Clínica X' (>= LIMIAR_SIMILARIDADE_PROVAVEL) — nome
# normalizado NÃO bate exatamente com o existente, por isso a regra 7 (exata) não
# dispara e cai mesmo na regra 8.
tmp, c = base_temporaria()
r_provavel = dedup.verificar_duplicado({'nome': 'Clinica Xx', 'concelho': 'Tomar'}, c)
verifica('regra 8 (similaridade >= 0.92): DUPLICADO_PROVAVEL',
         r_provavel['resultado'] == 'DUPLICADO_PROVAVEL' and r_provavel['regra'] == 'similaridade_nome', str(r_provavel))
verifica('regra 8: confiança registada', isinstance(r_provavel['confianca'], float) and r_provavel['confianca'] >= dedup.LIMIAR_SIMILARIDADE_PROVAVEL)
tmp.cleanup()

# 'Klinica X' ~ 0.888 de 'Clínica X' — entre os dois limiares.
tmp, c = base_temporaria()
r_revisao = dedup.verificar_duplicado({'nome': 'Klinica X', 'concelho': 'Tomar'}, c)
verifica('regra 8 (0.85 <= similaridade < 0.92): NECESSITA_REVISAO',
         r_revisao['resultado'] == 'NECESSITA_REVISAO', str(r_revisao))
tmp.cleanup()

tmp, c = base_temporaria()
r_baixa = dedup.verificar_duplicado({'nome': 'Restaurante Totalmente Diferente', 'concelho': 'Tomar'}, c)
verifica('regra 8 (similaridade baixa): NOVO', r_baixa['resultado'] == 'NOVO', str(r_baixa))
tmp.cleanup()

# --- Limiares exatos de similaridade ---
verifica('limiar DUPLICADO_PROVAVEL >= 0.92', dedup.LIMIAR_SIMILARIDADE_PROVAVEL == 0.92)
verifica('limiar NECESSITA_REVISAO >= 0.85', dedup.LIMIAR_SIMILARIDADE_REVISAO == 0.85)

# --- Ordem de prioridade: regra mais forte vence quando várias batem ---
tmp, c = base_temporaria()
# candidato bate na regra 2 (domínio) E teria batido na regra 7 (nome+concelho) —
# deve reportar a regra 2 (mais forte), não a 7.
r = dedup.verificar_duplicado({'nome': 'Clínica X', 'concelho': 'Tomar', 'dominio': 'https://clinicax.pt'}, c)
verifica('ordem de prioridade: domínio (regra 2) vence sobre nome+concelho (regra 7)', r['regra'] == 'dominio', str(r))
tmp.cleanup()

# --- Nenhuma correspondência: NOVO ---
tmp, c = base_temporaria()
r = dedup.verificar_duplicado({'nome': 'Oficina Z', 'concelho': 'Pombal', 'email': 'oficina@z.pt'}, c)
verifica('nenhuma correspondência: NOVO', r['resultado'] == 'NOVO', str(r))
verifica('NOVO: sem match_slug', r['match_slug'] is None)
tmp.cleanup()

# --- Determinismo ---
tmp, c = base_temporaria()
c1 = {'google_place_id': 'ChIJ-place-x'}
r1 = dedup.verificar_duplicado(c1, c)
r2 = dedup.verificar_duplicado(c1, c)
verifica('determinismo: mesma entrada produz o mesmo resultado', r1 == r2)
tmp.cleanup()

# --- avaliar_via_db (uso CLI standalone) ---
tmp = tempfile.TemporaryDirectory()
db_file = os.path.join(tmp.name, 'prospector.db')
c = sqlite3.connect(db_file)
c.execute('''CREATE TABLE leads(
    slug TEXT PRIMARY KEY, nome TEXT, morada TEXT, concelho TEXT, cidade TEXT,
    google_place_id TEXT, siteAntigo TEXT, current_website_url TEXT, dominio_normalizado TEXT,
    telefone TEXT, telefone_normalizado TEXT, whatsapp TEXT, whatsapp_normalizado TEXT,
    email TEXT, email_normalizado TEXT)''')
c.execute("INSERT INTO leads(slug, nome, google_place_id) VALUES ('clinica-x', 'Clínica X', 'ChIJ-place-x')")
c.commit(); c.close()
r = dedup.avaliar_via_db({'google_place_id': 'ChIJ-place-x'}, db_file)
verifica('avaliar_via_db: abre e fecha a sua própria ligação, mesmo resultado', r['resultado'] == 'DUPLICADO_EXATO', str(r))
tmp.cleanup()

print('Testes de deduplicação — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
