#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de conteúdo/contrato do MVP Comercial 1.

O Harteg Prospector é um plugin baseado em instruções (commands/skills em markdown) —
não existe um runtime único a testar em bloco. Este script verifica, por grep estrutural,
que os ficheiros que implementam cada requisito do MVP Comercial 1 contêm de facto as
regras exigidas (classificações, portão de produção, SEO/AEO/GEO, ausência de segredos,
regressão dos comandos antigos), complementando os testes de lógica pura em
testar_scoring.py, testar_portao.py e testar_migracao.py.

Corre local, sem rede, sem dependências. Uso: python3 scripts/testar_conteudo_mvp1.py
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


# --- Classificação (secção 7) ---
prosp_maps = ler('skills', 'prospeccao-maps', 'SKILL.md')
contem_todos('prospeccao-maps: todas as 8 classificações documentadas', prosp_maps,
             ['SEM_SITE', 'SITE_FRACO', 'SITE_RAZOAVEL', 'SITE_BOM', 'INATIVO',
              'DADOS_INSUFICIENTES', 'DIRETORIO_TERCEIROS', 'DUPLICADO'])
verifica('prospeccao-maps: SEM_SITE não é descartado automaticamente',
          prosp_maps and 'nunca descartar automaticamente' in prosp_maps.lower()
          or (prosp_maps and 'NUNCA descartar automaticamente' in prosp_maps))

prospectar = ler('commands', 'prospectar.md')
contem_todos('prospectar.md: as 3 flags de modo existem', prospectar, ['--todos', '--sem-site', '--site-fraco'])
verifica('prospectar.md: --todos é o padrão', prospectar and 'padrão' in prospectar and '--todos' in prospectar)

# --- Scoring (secção 8-9) ---
scoring_skill = ler('skills', 'scoring-oportunidade', 'SKILL.md')
contem_todos('scoring-oportunidade: os 4 limiares de estratégia documentados', scoring_skill,
             ['CALL_FIRST', 'CONCEITO_FIRST', 'DEMO_FIRST', 'HUMAN_REVIEW'])
verifica('scoring-oportunidade: score nunca autoriza produção sozinho',
          scoring_skill and 'nunca autoriza' in scoring_skill.lower() or (scoring_skill and 'nunca autorizam' in scoring_skill))

# --- Comandos de chamada e rondas (secção 10) ---
cold_call = ler('skills', 'cold-call', 'SKILL.md')
estados_chamada = ['NAO_CONTACTADO', 'NAO_ATENDEU', 'LIGAR_MAIS_TARDE', 'SEM_DECISOR', 'PEDIU_EMAIL',
                   'INTERESSADO_EM_CONCEITO', 'INTERESSADO_EM_DEMO', 'INTERESSADO_EM_REUNIAO',
                   'FOLLOWUP_AGENDADO', 'SEM_INTERESSE', 'JA_TEM_FORNECEDOR']
contem_todos('cold-call: todos os 11 estados de call_status documentados', cold_call, estados_chamada)

for cmd in ('preparar-chamada', 'registar-chamada', 'selecionar-ronda', 'relatorio-ronda',
            'criar-conceito', 'aprovar-conceito', 'aprovar-demo', 'criar-site', 'auditar-site'):
    verifica('comando novo existe: /%s' % cmd, ler('commands', cmd + '.md') is not None)

rondas_skill = ler('skills', 'rondas-comerciais', 'SKILL.md')
verifica('rondas-comerciais: máximo de 5 demos documentado', rondas_skill and '5' in rondas_skill)
verifica('rondas-comerciais: máximo de 10 conceitos documentado', rondas_skill and '10' in rondas_skill)

# --- Conceito rápido (secção 10) — nunca produz backend/CRM/chatbot real ---
conceito_skill = ler('skills', 'conceito-rapido', 'SKILL.md')
verifica('conceito-rapido: lista explicitamente o que NUNCA inclui',
          conceito_skill and 'NUNCA inclui' in conceito_skill)
contem_todos('conceito-rapido: exclui backend/CRM/chatbot/formulários/publicação', conceito_skill,
             ['Backend', 'CRM real', 'chatbot real', 'formulários de produção', 'publicação'])

# --- Portão de produção (secção 11) ---
portao_skill = ler('skills', 'portao-producao', 'SKILL.md')
verifica('portao-producao: menciona PRODUÇÃO BLOQUEADA', portao_skill and 'PRODUÇÃO BLOQUEADA' in portao_skill)
for cmd in ('redesenhar', 'criar-site'):
    texto = ler('commands', cmd + '.md')
    verifica('%s.md: chama o portão de produção antes de gerar HTML' % cmd,
              texto and 'portao_producao.py' in texto and 'PRODUÇÃO BLOQUEADA' in texto)

# --- criar-site: nunca inventar dados (secção 12) ---
criar_site = ler('commands', 'criar-site.md')
contem_todos('criar-site.md: lista de dados que nunca podem ser inventados', criar_site,
             ['serviços', 'preços', 'horários', 'equipa', 'credenciais', 'testemunhos',
              'avaliações', 'prémios', 'morada', 'promoções'])

# --- SEO/AEO/GEO (secção 13) ---
seo_skill = ler('skills', 'seo-aeo-geo', 'SKILL.md')
verifica('seo-aeo-geo: as 3 secções (SEO/AEO/GEO) existem',
          seo_skill and '## SEO' in seo_skill and '## AEO' in seo_skill and '## GEO' in seo_skill)
verifica('seo-aeo-geo: proíbe FAQ falsa/perguntas inventadas',
          seo_skill and 'nunca inventar perguntas' in seo_skill.lower())
verifica('ficha de entidade GEO existe', os.path.isfile(
    os.path.join(PLUGIN, 'skills', 'seo-aeo-geo', 'references', 'ficha-entidade-template.md')))

# --- Auditoria (secção 14) ---
auditar = ler('commands', 'auditar-site.md')
contem_todos('auditar-site.md: os 3 estados de auditoria existem', auditar, ['PASSOU', 'AVISO', 'BLOQUEADO'])
contem_todos('auditar-site.md: os 8 scores/estados exigidos existem', auditar,
             ['seo_score', 'aeo_score', 'geo_score', 'performance_score', 'accessibility_score',
              'factual_review_status', 'schema_status', 'security_status'])

# --- CRM/chatbot — preparação, não produção (secção 15) ---
arquitetura = None
if os.path.isfile(os.path.join(RAIZ, 'docs', 'arquitetura-crm-chatbot-futura.md')):
    arquitetura = open(os.path.join(RAIZ, 'docs', 'arquitetura-crm-chatbot-futura.md'), encoding='utf-8').read()
verifica('docs/arquitetura-crm-chatbot-futura.md existe', arquitetura is not None)
verifica('arquitetura futura: separa explicitamente CRM interno HARTEG vs CRM do cliente',
          arquitetura and 'CRM interno da HARTEG' in arquitetura and 'CRM do cliente' in arquitetura)
verifica('arquitetura futura: declara que nada foi implementado nesta fase',
          arquitetura and 'Nenhuma tabela' in arquitetura)

# --- Dashboard (secção 16) ---
dash = ler('skills', 'dashboard-leads', 'references', 'dashboard-template.html')
verifica('dashboard: filtros do Pipeline existem (PIPE_FILTROS)', dash and 'PIPE_FILTROS' in dash)
verifica('dashboard: filtros de Sites existem (SITES_FILTROS)', dash and 'SITES_FILTROS' in dash)
verifica('dashboard: novos estágios do pipeline (contacto/interessado/conceito/auditoria)',
          dash and all(s in dash for s in ['contacto', 'interessado', 'conceito', 'auditoria']))
verifica('dashboard: sidebar/paleta/tipografia preservadas (variáveis --paper/--accent mantidas)',
          dash and '--paper:#F0EEE5' in dash and '--accent:#D97757' in dash)

# --- Ausência de segredos no frontend (regressão + MVP1) ---
dash_server = ler('skills', 'dashboard-leads', 'references', 'dashboard-server.py')
verifica("dashboard-server.py: a senha nunca é devolvida pela API (hg.pop('senha'...))",
          dash_server and "hg.pop('senha'" in dash_server)
verifica('dashboard-template.html: nunca lê HG.senha diretamente (só senhaDefinida)',
          dash and 'HG.senha' not in dash.replace('HG.senhaDefinida', ''))

# --- macOS: publicador continua em dry-run (regressão da secção 18) ---
publicar_sh = None
sh_path = os.path.join(PLUGIN, 'skills', 'deploy-hostinger', 'references', 'publicar-agora.sh')
if os.path.isfile(sh_path):
    publicar_sh = open(sh_path, encoding='utf-8').read()
verifica('publicar-agora.sh continua a existir', publicar_sh is not None)
verifica('publicar-agora.sh: continua só em DRY-RUN (nunca chama curl)',
          publicar_sh and 'DRY-RUN' in publicar_sh and 'curl ' not in publicar_sh and 'curl\t' not in publicar_sh)

# --- Regressão dos comandos antigos (secção 21, item 14) ---
for cmd in ('setup', 'redesenhar', 'editor', 'publicar', 'proposta', 'respostas', 'followup', 'contrato'):
    verifica('comando antigo continua a existir: /%s' % cmd, ler('commands', cmd + '.md') is not None)
publicar_md = ler('commands', 'publicar.md')
verifica('publicar.md: continua a exigir a palavra PUBLICAR', publicar_md and 'PUBLICAR' in publicar_md)
proposta_md = ler('commands', 'proposta.md')
verifica('proposta.md: continua a exigir a palavra PROPOR', proposta_md and 'PROPOR' in proposta_md)

print('Testes de conteúdo do MVP Comercial 1 — %d falha(s)' % len(falhas))
if falhas:
    print('FALHAS:')
    for f in falhas:
        print('  ✗ ' + f)
    sys.exit(1)
print('RESULTADO: OK')
