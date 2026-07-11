#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harteg Prospector — motor de scoring de oportunidade (determinístico, sem dependências).

Calcula o opportunity_score (0-100), o breakdown explicável e a estratégia
comercial recomendada, a partir dos sinais recolhidos durante a prospeção.

Este score NUNCA autoriza produção de site sozinho — só recomenda uma
estratégia de abordagem. A autorização de produção depende sempre de
aprovação humana explícita (ver skill `portao-producao`, references/portao_producao.py).

Uso:
  python3 references/scoring.py '{"opportunity_type": "SEM_SITE", "negocio_ativo": true, ...}'
  echo '{...}' | python3 references/scoring.py -

Entrada esperada (todos os campos são opcionais; ausentes contam como
"desconhecido"/falso, nunca inventados):
  opportunity_type: SEM_SITE | SITE_FRACO | SITE_RAZOAVEL | SITE_BOM | INATIVO
                     | DADOS_INSUFICIENTES | DIRETORIO_TERCEIROS | DUPLICADO
  negocio_ativo, atividade_recente_3anos, avaliacoes_recentes: bool
  nota: float, avaliacoes: int
  tem_telefone, tem_email, tem_whatsapp: bool
  redes_sociais_ativas, imagens_utilizaveis, identidade_visual_utilizavel,
  servicos_verificaveis, acesso_decisor_provavel, duplicado,
  possivel_encerramento, dados_contraditorios, risco_factual, setor_sensivel: bool
  data_confidence: ALTA | MEDIA | BAIXA
  valor_potencial: ALTO | MEDIO | BAIXO
  source_count: int

Devolve JSON em stdout com: opportunity_score, score_breakdown,
qualification_reason, discard_reason, outreach_strategy,
outreach_strategy_reason, human_review_required, production_level.
"""
import json
import sys

# Pesos configuráveis — ajustar aqui sem tocar na lógica de cálculo abaixo.
PESOS_POSITIVOS = {
    'sem_site': 14,
    'site_fraco': 10,
    'negocio_ativo': 10,
    'atividade_recente': 6,
    'nota_alta': 10,          # nota >= 4.7
    'nota_media': 5,          # nota >= 4.3
    'muitas_avaliacoes': 8,   # avaliacoes >= 40
    'algumas_avaliacoes': 4,  # avaliacoes >= 15
    'avaliacoes_recentes': 4,
    'tem_contacto': 8,
    'redes_sociais_ativas': 4,
    'imagens_utilizaveis': 5,
    'identidade_visual_utilizavel': 3,
    'servicos_verificaveis': 4,
    'valor_potencial_alto': 8,
    'valor_potencial_medio': 4,
    'acesso_decisor_provavel': 6,
    'dados_suficientes': 3,
}

PESOS_NEGATIVOS = {
    'possivel_encerramento': -20,
    'dados_contraditorios': -10,
    'sem_contacto': -15,
    'sem_atividade_recente': -8,
    'poucas_fontes': -6,
    'site_bom': -25,
    'duplicado': -100,
    'dados_insuficientes': -20,
    'diretorio_terceiros': -12,
    'confianca_baixa': -10,
    'confianca_media': -4,
    'risco_factual': -12,
    'setor_sensivel': -6,
}

BASE = 50
TIPOS_DESCARTE_DIRETO = {'DUPLICADO', 'SITE_BOM'}


def calcular_score(d):
    """d: dict com os sinais recolhidos. Devolve (score:int, breakdown:list[dict])."""
    breakdown = []

    def soma(chave, tabela, condicao, motivo):
        if condicao:
            breakdown.append({'fator': chave, 'pontos': tabela[chave], 'motivo': motivo})

    tipo = (d.get('opportunity_type') or '').upper()
    nota = d.get('nota')
    avaliacoes = d.get('avaliacoes')
    tem_contacto = bool(d.get('tem_telefone') or d.get('tem_email') or d.get('tem_whatsapp'))
    confianca = (d.get('data_confidence') or '').upper()
    source_count = d.get('source_count') or 0
    nota_alta = isinstance(nota, (int, float)) and nota >= 4.7
    nota_media = isinstance(nota, (int, float)) and nota >= 4.3
    muitas_avaliacoes = isinstance(avaliacoes, (int, float)) and avaliacoes >= 40
    algumas_avaliacoes = isinstance(avaliacoes, (int, float)) and avaliacoes >= 15
    valor_potencial = (d.get('valor_potencial') or '').upper()

    # --- fatores positivos ---
    soma('sem_site', PESOS_POSITIVOS, tipo == 'SEM_SITE',
         'Negócio sem presença web própria — maior oportunidade de conversão')
    soma('site_fraco', PESOS_POSITIVOS, tipo == 'SITE_FRACO',
         'Site ativo mas com falhas objetivas')
    soma('negocio_ativo', PESOS_POSITIVOS, d.get('negocio_ativo') is True,
         'Negócio confirmado ativo')
    soma('atividade_recente', PESOS_POSITIVOS, d.get('atividade_recente_3anos') is True,
         'Atividade pública nos últimos 3 anos')
    soma('nota_alta', PESOS_POSITIVOS, nota_alta, 'Nota Google ≥ 4.7')
    if not nota_alta:
        soma('nota_media', PESOS_POSITIVOS, nota_media, 'Nota Google ≥ 4.3')
    soma('muitas_avaliacoes', PESOS_POSITIVOS, muitas_avaliacoes, 'Muitas avaliações (≥ 40)')
    if not muitas_avaliacoes:
        soma('algumas_avaliacoes', PESOS_POSITIVOS, algumas_avaliacoes, 'Avaliações moderadas (≥ 15)')
    soma('avaliacoes_recentes', PESOS_POSITIVOS, d.get('avaliacoes_recentes') is True,
         'Avaliações recentes')
    soma('tem_contacto', PESOS_POSITIVOS, tem_contacto,
         'Contacto direto disponível (telefone/e-mail/WhatsApp)')
    soma('redes_sociais_ativas', PESOS_POSITIVOS, d.get('redes_sociais_ativas') is True,
         'Redes sociais ativas')
    soma('imagens_utilizaveis', PESOS_POSITIVOS, d.get('imagens_utilizaveis') is True,
         'Imagens reais utilizáveis')
    soma('identidade_visual_utilizavel', PESOS_POSITIVOS, d.get('identidade_visual_utilizavel') is True,
         'Identidade visual aproveitável')
    soma('servicos_verificaveis', PESOS_POSITIVOS, d.get('servicos_verificaveis') is True,
         'Serviços verificáveis em fontes públicas')
    soma('valor_potencial_alto', PESOS_POSITIVOS, valor_potencial == 'ALTO',
         'Elevado valor potencial por cliente')
    if valor_potencial != 'ALTO':
        soma('valor_potencial_medio', PESOS_POSITIVOS, valor_potencial == 'MEDIO',
             'Valor potencial médio por cliente')
    soma('acesso_decisor_provavel', PESOS_POSITIVOS, d.get('acesso_decisor_provavel') is True,
         'Acesso provável ao decisor')
    soma('dados_suficientes', PESOS_POSITIVOS, source_count >= 2,
         'Dados confirmados por 2+ fontes')

    # --- fatores negativos ---
    soma('possivel_encerramento', PESOS_NEGATIVOS, d.get('possivel_encerramento') is True,
         'Sinais de possível encerramento')
    soma('dados_contraditorios', PESOS_NEGATIVOS, d.get('dados_contraditorios') is True,
         'Dados contraditórios entre fontes')
    soma('sem_contacto', PESOS_NEGATIVOS, not tem_contacto,
         'Nenhum contacto direto confirmado')
    soma('sem_atividade_recente', PESOS_NEGATIVOS, d.get('atividade_recente_3anos') is False,
         'Sem atividade pública recente')
    soma('poucas_fontes', PESOS_NEGATIVOS, source_count < 2,
         'Menos de 2 fontes independentes')
    soma('site_bom', PESOS_NEGATIVOS, tipo == 'SITE_BOM',
         'Site atual já é bom — sem oportunidade objetiva')
    soma('duplicado', PESOS_NEGATIVOS, tipo == 'DUPLICADO' or d.get('duplicado') is True,
         'Lead duplicado de negócio já avaliado')
    soma('dados_insuficientes', PESOS_NEGATIVOS, tipo == 'DADOS_INSUFICIENTES',
         'Dados insuficientes para qualificar com confiança')
    soma('diretorio_terceiros', PESOS_NEGATIVOS, tipo == 'DIRETORIO_TERCEIROS',
         'Presença apenas em diretório de terceiros')
    soma('confianca_baixa', PESOS_NEGATIVOS, confianca == 'BAIXA',
         'Confiança baixa nos dados recolhidos')
    if confianca != 'BAIXA':
        soma('confianca_media', PESOS_NEGATIVOS, confianca == 'MEDIA',
             'Confiança média nos dados recolhidos')
    soma('risco_factual', PESOS_NEGATIVOS, d.get('risco_factual') is True,
         'Risco de afirmar algo não verificável')
    soma('setor_sensivel', PESOS_NEGATIVOS, d.get('setor_sensivel') is True,
         'Setor sensível (ex.: saúde, jurídico) exige mais cuidado factual')

    pontos = BASE + sum(item['pontos'] for item in breakdown)
    score = max(0, min(100, round(pontos)))
    return score, breakdown


def recomendar_estrategia(score, d):
    """Devolve (outreach_strategy, motivo, human_review_required, discard_reason)."""
    tipo = (d.get('opportunity_type') or '').upper()
    confianca = (d.get('data_confidence') or '').upper()

    if tipo in TIPOS_DESCARTE_DIRETO or d.get('duplicado') is True:
        motivo = 'Site atual já é bom' if tipo == 'SITE_BOM' else 'Lead duplicado'
        return None, 'Descartado automaticamente: ' + motivo, True, motivo

    dados_fracos = (confianca == 'BAIXA' or d.get('dados_contraditorios') is True
                    or tipo == 'DADOS_INSUFICIENTES')

    if score < 60 or dados_fracos:
        return ('HUMAN_REVIEW',
                'Score abaixo de 60 ou dados insuficientes/contraditórios — decisão humana antes de prosseguir',
                True, None)

    if score < 75:
        return 'CALL_FIRST', 'Score entre 60 e 74 — abordagem telefónica primeiro', False, None

    if score < 88:
        boa_base = (d.get('imagens_utilizaveis') is True and d.get('identidade_visual_utilizavel') is True
                    and confianca == 'ALTA')
        if boa_base:
            return ('CONCEITO_FIRST',
                    'Score entre 75 e 87, com imagens/identidade visual e dados de alta confiança — '
                    'conceito rápido pode anteceder a chamada',
                    False, None)
        return ('CALL_FIRST',
                'Score entre 75 e 87, mas sem base visual suficiente para um conceito imediato — chamada primeiro',
                False, None)

    # score >= 88
    return ('DEMO_FIRST',
            'Score ≥ 88 — candidato a demo completa, mas SEMPRE sujeito a aprovação humana explícita',
            True, None)


def avaliar(d):
    score, breakdown = calcular_score(d)
    estrategia, motivo, revisao_humana, discard_reason = recomendar_estrategia(score, d)
    return {
        'opportunity_score': score,
        'score_breakdown': breakdown,
        'qualification_reason': None if discard_reason else motivo,
        'discard_reason': discard_reason,
        'outreach_strategy': estrategia,
        'outreach_strategy_reason': motivo,
        'human_review_required': revisao_humana,
        # O score nunca autoriza produção sozinho — ver scripts/portao_producao.py.
        'production_level': 'NENHUMA',
    }


def main():
    if len(sys.argv) > 1 and sys.argv[1] != '-':
        bruto = sys.argv[1]
    else:
        bruto = sys.stdin.read()
    try:
        dados = json.loads(bruto)
    except Exception as e:
        print(json.dumps({'erro': 'JSON inválido: %s' % e}, ensure_ascii=False))
        sys.exit(1)
    print(json.dumps(avaliar(dados), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
