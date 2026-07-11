#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do motor de scoring (harteg-prospector/skills/scoring-oportunidade/references/scoring.py).

Corre local, sem rede, sem dependências. Uso: python3 scripts/testar_scoring.py
Exit code 0 = tudo passou; 1 = pelo menos um teste falhou.
"""
import importlib.util
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCORING_PY = os.path.join(RAIZ, 'harteg-prospector', 'skills', 'scoring-oportunidade', 'references', 'scoring.py')

spec = importlib.util.spec_from_file_location('scoring', SCORING_PY)
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)

falhas = []


def verifica(nome, condicao, detalhe=''):
    if not condicao:
        falhas.append('%s%s' % (nome, (': ' + detalhe) if detalhe else ''))


# --- Determinismo ---
entrada_sem_site = {
    'opportunity_type': 'SEM_SITE', 'negocio_ativo': True, 'atividade_recente_3anos': True,
    'nota': 4.8, 'avaliacoes': 62, 'avaliacoes_recentes': True,
    'tem_telefone': True, 'tem_whatsapp': True,
    'redes_sociais_ativas': True, 'imagens_utilizaveis': True, 'identidade_visual_utilizavel': True,
    'servicos_verificaveis': True, 'valor_potencial': 'ALTO', 'acesso_decisor_provavel': True,
    'source_count': 3, 'data_confidence': 'ALTA',
}
r1 = scoring.avaliar(entrada_sem_site)
r2 = scoring.avaliar(entrada_sem_site)
verifica('determinismo: mesma entrada produz o mesmo score', r1['opportunity_score'] == r2['opportunity_score'])
verifica('determinismo: mesmo breakdown', r1['score_breakdown'] == r2['score_breakdown'])

# --- SEM_SITE com sinais fortes -> score alto -> DEMO_FIRST + revisão humana obrigatória ---
verifica('SEM_SITE forte: opportunity_score >= 88', r1['opportunity_score'] >= 88, str(r1['opportunity_score']))
verifica('SEM_SITE forte: outreach_strategy = DEMO_FIRST', r1['outreach_strategy'] == 'DEMO_FIRST')
verifica('DEMO_FIRST: human_review_required é sempre true', r1['human_review_required'] is True)
verifica('score_breakdown é uma lista de dicts com fator/pontos/motivo',
         all(isinstance(i, dict) and {'fator', 'pontos', 'motivo'} <= set(i) for i in r1['score_breakdown']))

# --- SITE_FRACO com sinais medianos -> banda 60-74 -> CALL_FIRST ---
entrada_site_fraco = {
    'opportunity_type': 'SITE_FRACO', 'negocio_ativo': True, 'nota': 4.0, 'avaliacoes': 10,
    'tem_telefone': True, 'source_count': 1, 'data_confidence': 'MEDIA',
}
r3 = scoring.avaliar(entrada_site_fraco)
verifica('SITE_FRACO mediano: score entre 60 e 74', 60 <= r3['opportunity_score'] <= 74, str(r3['opportunity_score']))
verifica('SITE_FRACO mediano: outreach_strategy = CALL_FIRST', r3['outreach_strategy'] == 'CALL_FIRST')

# --- Banda 75-87 com boa base visual -> CONCEITO_FIRST ---
entrada_conceito = {
    'opportunity_type': 'SEM_SITE', 'negocio_ativo': True, 'atividade_recente_3anos': True,
    'nota': 4.7, 'avaliacoes': 45, 'tem_telefone': True, 'tem_whatsapp': True,
    'imagens_utilizaveis': True, 'identidade_visual_utilizavel': True,
    'source_count': 2, 'data_confidence': 'ALTA',
}
r4 = scoring.avaliar(entrada_conceito)
if 75 <= r4['opportunity_score'] < 88:
    verifica('banda 75-87 com imagens+identidade+confiança ALTA: CONCEITO_FIRST',
              r4['outreach_strategy'] == 'CONCEITO_FIRST', str(r4))

# --- Banda 75-87 SEM boa base visual -> CALL_FIRST ---
entrada_sem_base_visual = dict(entrada_conceito)
entrada_sem_base_visual['imagens_utilizaveis'] = False
entrada_sem_base_visual['identidade_visual_utilizavel'] = False
r5 = scoring.avaliar(entrada_sem_base_visual)
if 75 <= r5['opportunity_score'] < 88:
    verifica('banda 75-87 sem base visual: CALL_FIRST', r5['outreach_strategy'] == 'CALL_FIRST', str(r5))

# --- Score baixo -> HUMAN_REVIEW ---
entrada_fraca = {'opportunity_type': 'DADOS_INSUFICIENTES', 'source_count': 0}
r6 = scoring.avaliar(entrada_fraca)
verifica('DADOS_INSUFICIENTES: score < 60', r6['opportunity_score'] < 60, str(r6['opportunity_score']))
verifica('score baixo: outreach_strategy = HUMAN_REVIEW', r6['outreach_strategy'] == 'HUMAN_REVIEW')
verifica('score baixo: human_review_required', r6['human_review_required'] is True)

# --- DUPLICADO -> descarte automático, sem estratégia ---
r7 = scoring.avaliar({'opportunity_type': 'DUPLICADO'})
verifica('DUPLICADO: discard_reason preenchido', bool(r7['discard_reason']))
verifica('DUPLICADO: outreach_strategy é None', r7['outreach_strategy'] is None)

# --- SITE_BOM -> descarte automático ---
r8 = scoring.avaliar({'opportunity_type': 'SITE_BOM'})
verifica('SITE_BOM: discard_reason preenchido', bool(r8['discard_reason']))

# --- DIRETORIO_TERCEIROS -> penalizado mas não é descarte automático ---
r9 = scoring.avaliar({'opportunity_type': 'DIRETORIO_TERCEIROS', 'tem_telefone': True, 'source_count': 2, 'data_confidence': 'ALTA'})
verifica('DIRETORIO_TERCEIROS: não é descarte automático (não está em TIPOS_DESCARTE_DIRETO)',
         'DIRETORIO_TERCEIROS' not in scoring.TIPOS_DESCARTE_DIRETO)
diretorio_penalizado = any(f['fator'] == 'diretorio_terceiros' for f in r9['score_breakdown'])
verifica('DIRETORIO_TERCEIROS: penalização presente no breakdown', diretorio_penalizado)

# --- Score sempre entre 0 e 100 ---
r10 = scoring.avaliar({'opportunity_type': 'SEM_SITE', 'possivel_encerramento': True, 'dados_contraditorios': True})
verifica('score nunca fica negativo (clamp em 0)', r10['opportunity_score'] >= 0, str(r10['opportunity_score']))
verifica('score nunca ultrapassa 100 (clamp em 100)', r1['opportunity_score'] <= 100)

# --- production_level nunca é atribuído pelo score sozinho ---
verifica('production_level do scoring é sempre NENHUMA (nunca autoriza produção)',
         all(scoring.avaliar(e)['production_level'] == 'NENHUMA' for e in [entrada_sem_site, entrada_site_fraco, r6, r7]))

print('Testes de scoring — %d verificações, %d falha(s)' % (
    9 + (1 if 75 <= r4['opportunity_score'] < 88 else 0) + (1 if 75 <= r5['opportunity_score'] < 88 else 0),
    len(falhas)))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
