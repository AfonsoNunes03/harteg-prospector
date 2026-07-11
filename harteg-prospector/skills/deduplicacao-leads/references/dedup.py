#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harteg Prospector — deduplicação de leads (determinístico, sem dependências).

Verifica se um candidato a lead já existe em prospector.db, por ordem de força
do sinal: Google Place ID > domínio > telefone > WhatsApp > e-mail > nome+morada
(identificadores fortes, resultado DUPLICADO_EXATO — seguro para atualizar o
lead existente sem intervenção humana) > nome+concelho > similaridade de nome
na mesma localidade (sinais fracos, nunca fundidos automaticamente — resultado
DUPLICADO_PROVAVEL ou NECESSITA_REVISAO, vão para a fila de revisão humana).

Este script NUNCA produz PERFIL_SECUNDARIO nem FILIAL_REAL — são resoluções
que só um humano pode atribuir ao rever a fila (`leads_revisao_duplicados`),
porque distinguir "duplicado" de "filial legítima" exige julgamento que os
sinais disponíveis (nome, morada, telefone) não permitem automatizar com
segurança (ex.: uma filial pode legitimamente partilhar telefone central).

Uso:
  python3 references/dedup.py '{"nome": "...", "concelho": "Tomar", ...}' --db prospector.db
  echo '{...}' | python3 references/dedup.py - --db prospector.db

Entrada esperada (todos os campos são opcionais; ausentes são ignorados, nunca
inventados): nome, morada, concelho, cidade, google_place_id, dominio (URL
crua do site), telefone, whatsapp, email.

Devolve JSON em stdout: {resultado, regra, match_slug, confianca, motivo}, em que
resultado é um de: NOVO | DUPLICADO_EXATO | DUPLICADO_PROVAVEL | NECESSITA_REVISAO.
"""
import difflib
import json
import re
import sqlite3
import sys
import unicodedata

LIMIAR_SIMILARIDADE_PROVAVEL = 0.92
LIMIAR_SIMILARIDADE_REVISAO = 0.85


def normalizar_texto(s):
    """Minúsculas, sem acentos, só letras/dígitos/espaços — usado para nome/morada/concelho."""
    if not s:
        return ''
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    s = s.lower()
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


# Morada mantém dígitos (o nº da porta importa) — mesma normalização de texto.
normalizar_morada = normalizar_texto


def normalizar_dominio(url):
    """Remove protocolo, 'www.', caminho/query, barra final. '' se não houver domínio."""
    if not url:
        return ''
    u = url.strip().lower()
    u = re.sub(r'^[a-z][a-z0-9+.\-]*://', '', u)
    u = re.sub(r'^www\.', '', u)
    u = re.split(r'[/?#]', u, 1)[0]
    return u.rstrip('/')


def normalizar_telefone(tel):
    """Só dígitos, normalizado para o formato '351XXXXXXXXX'. '' se vazio."""
    if not tel:
        return ''
    digitos = re.sub(r'\D', '', tel)
    if digitos.startswith('00351'):
        digitos = digitos[2:]
    if len(digitos) == 9:
        digitos = '351' + digitos
    return digitos


def normalizar_email(email):
    if not email:
        return ''
    return email.strip().lower()


def similaridade(a, b):
    """0..1, via difflib (stdlib, sem dependências) sobre o texto normalizado."""
    return difflib.SequenceMatcher(None, normalizar_texto(a), normalizar_texto(b)).ratio()


def _registar_normalizadores_sql(conexao):
    """Regista as funções de normalização como funções SQL — permite comparar o
    candidato contra os campos EM BRUTO da tabela (siteAntigo, telefone, nome, ...),
    não só contra as colunas *_normalizado (que só leads criados/atualizados após a
    Fase 1 têm preenchidas). Sem isto, leads antigos nunca seriam encontrados."""
    conexao.create_function('norm_texto', 1, normalizar_texto)
    conexao.create_function('norm_dominio', 1, normalizar_dominio)
    conexao.create_function('norm_tel', 1, normalizar_telefone)
    conexao.create_function('norm_email', 1, normalizar_email)


def _resultado(resultado, regra=None, match_slug=None, confianca=None, motivo=None):
    return {'resultado': resultado, 'regra': regra, 'match_slug': match_slug,
            'confianca': confianca, 'motivo': motivo}


def verificar_duplicado(candidato, conexao):
    """candidato: dict (nome, morada, concelho, cidade, google_place_id, dominio,
    telefone, whatsapp, email). conexao: sqlite3.Connection ABERTA (o chamador é
    dono dela — este script nunca a fecha). Aplica as 8 regras por ordem de força
    do sinal e devolve no primeiro que bater; NOVO se nenhuma bater."""
    _registar_normalizadores_sql(conexao)

    place_id = (candidato.get('google_place_id') or '').strip()
    dominio_norm = normalizar_dominio(candidato.get('dominio'))
    tel_norm = normalizar_telefone(candidato.get('telefone'))
    whats_norm = normalizar_telefone(candidato.get('whatsapp'))
    email_norm = normalizar_email(candidato.get('email'))
    nome_norm = normalizar_texto(candidato.get('nome'))
    morada_norm = normalizar_morada(candidato.get('morada'))
    concelho_norm = normalizar_texto(candidato.get('concelho') or candidato.get('cidade'))

    # 1. Google Place ID — identificador mais forte possível, 1:1 com o negócio real.
    if place_id:
        row = conexao.execute('SELECT slug FROM leads WHERE google_place_id=?', (place_id,)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'google_place_id', row[0], 1.0,
                               'Mesmo Google Place ID de um lead já existente')

    # 2. Domínio — compara contra a coluna pré-normalizada e, para leads antigos sem
    #    ela preenchida, contra siteAntigo/current_website_url normalizados na hora.
    if dominio_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE dominio_normalizado=? "
            "OR norm_dominio(siteAntigo)=? OR norm_dominio(current_website_url)=? LIMIT 1",
            (dominio_norm, dominio_norm, dominio_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'dominio', row[0], 1.0,
                               'Mesmo domínio (%s) de um lead já existente' % dominio_norm)

    # 3. Telefone
    if tel_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE telefone_normalizado=? OR norm_tel(telefone)=? LIMIT 1",
            (tel_norm, tel_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'telefone', row[0], 1.0,
                               'Mesmo telefone de um lead já existente')

    # 4. WhatsApp
    if whats_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE whatsapp_normalizado=? OR norm_tel(whatsapp)=? LIMIT 1",
            (whats_norm, whats_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'whatsapp', row[0], 1.0,
                               'Mesmo WhatsApp de um lead já existente')

    # 5. E-mail
    if email_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE email_normalizado=? OR norm_email(email)=? LIMIT 1",
            (email_norm, email_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'email', row[0], 1.0,
                               'Mesmo e-mail de um lead já existente')

    # 6. Nome + morada exatos — ainda um identificador forte (endereço completo é
    #    específico), seguro para auto-merge.
    if nome_norm and morada_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE norm_texto(nome)=? AND norm_texto(morada)=? LIMIT 1",
            (nome_norm, morada_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_EXATO', 'nome_morada', row[0], 1.0,
                               'Mesmo nome e morada de um lead já existente')

    # 7. Nome + concelho (sem morada a bater) — sinal fraco: vários negócios podem
    #    partilhar nome e concelho legitimamente. Nunca auto-merge, só revisão.
    if nome_norm and concelho_norm:
        row = conexao.execute(
            "SELECT slug FROM leads WHERE norm_texto(nome)=? "
            "AND norm_texto(COALESCE(NULLIF(concelho,''), cidade))=? LIMIT 1",
            (nome_norm, concelho_norm)).fetchone()
        if row:
            return _resultado('DUPLICADO_PROVAVEL', 'nome_concelho', row[0], None,
                               'Mesmo nome e concelho de um lead já existente, sem morada para confirmar')

    # 8. Similaridade de nome dentro do mesmo concelho/cidade — o sinal mais fraco,
    #    nunca auto-merge.
    if nome_norm and concelho_norm:
        candidatos = conexao.execute(
            "SELECT slug, nome FROM leads WHERE norm_texto(COALESCE(NULLIF(concelho,''), cidade))=?",
            (concelho_norm,)).fetchall()
        melhor_slug, melhor_score = None, 0.0
        for slug, nome_existente in candidatos:
            score = similaridade(candidato.get('nome') or '', nome_existente or '')
            if score > melhor_score:
                melhor_slug, melhor_score = slug, score
        if melhor_slug and melhor_score >= LIMIAR_SIMILARIDADE_PROVAVEL:
            return _resultado('DUPLICADO_PROVAVEL', 'similaridade_nome', melhor_slug, melhor_score,
                               'Nome muito semelhante (%.2f) a um lead já existente no mesmo concelho' % melhor_score)
        if melhor_slug and melhor_score >= LIMIAR_SIMILARIDADE_REVISAO:
            return _resultado('NECESSITA_REVISAO', 'similaridade_nome', melhor_slug, melhor_score,
                               'Nome parecido (%.2f) com um lead já existente no mesmo concelho — confirmar manualmente' % melhor_score)

    return _resultado('NOVO', motivo='Nenhuma correspondência encontrada')


def avaliar_via_db(candidato, caminho_db):
    conexao = sqlite3.connect(caminho_db)
    try:
        return verificar_duplicado(candidato, conexao)
    finally:
        conexao.close()


def main():
    args = sys.argv[1:]
    if not args:
        print(json.dumps({'erro': "uso: dedup.py '{json candidato}' --db prospector.db"}, ensure_ascii=False))
        sys.exit(1)

    bruto = args[0] if args[0] != '-' else sys.stdin.read()
    try:
        candidato = json.loads(bruto)
    except Exception as e:
        print(json.dumps({'erro': 'JSON inválido: %s' % e}, ensure_ascii=False))
        sys.exit(1)

    caminho_db = None
    i = 1
    while i < len(args):
        if args[i] == '--db' and i + 1 < len(args):
            caminho_db = args[i + 1]
            i += 2
        else:
            i += 1

    if not caminho_db:
        print(json.dumps({'erro': "uso: dedup.py '{json candidato}' --db prospector.db"}, ensure_ascii=False))
        sys.exit(1)

    print(json.dumps(avaliar_via_db(candidato, caminho_db), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
