#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validação estrutural do repositório Harteg Prospector.

Corre local, sem rede e sem credenciais. Não altera nenhum ficheiro.
Compatível com macOS, Linux e Windows (só usa a biblioteca padrão).

Uso: python3 scripts/validar-estrutura.py

Exit code 0  -> tudo passou (podem existir avisos, mas nenhum erro).
Exit code 1  -> encontrou pelo menos um erro.

O que valida:
  - ficheiros essenciais do plugin existem;
  - JSON de plugin.json / marketplace.json é válido e consistente entre si;
  - os 9 comandos e as 6 skills esperados existem;
  - cada comando que refere uma skill aponta para uma skill que existe;
  - cada skill que refere um ficheiro em references/ aponta para um
    ficheiro que existe nessa mesma skill;
  - links relativos estáticos em HTML apontam para ficheiros existentes
    (ignora placeholders como [slug], __X__ e {{X}}, e URLs externos);
  - placeholders {{...}} usados no template do contrato estão todos
    documentados na lista "PLACEHOLDERS OBRIGATÓRIOS" (aviso, não erro,
    se faltar algum — é uma lacuna de documentação, não uma referência
    partida);
  - não sobrevivem referências antigas/inconsistentes (HostGator, cPanel,
    CPF/CNPJ, R$, pt-BR, +55, registro.br, .com.br, o username GitHub
    errado) fora dos ficheiros onde isso é esperado por documentarem
    explicitamente a migração/histórico (ver ALLOWLIST_TERMOS_ANTIGOS).
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(RAIZ, 'harteg-prospector')

erros = []
avisos = []


def erro(msg):
    erros.append(msg)


def aviso(msg):
    avisos.append(msg)


def rel(caminho):
    return os.path.relpath(caminho, RAIZ)


# ---------------------------------------------------------------------------
# 1. Ficheiros essenciais
# ---------------------------------------------------------------------------
ESSENCIAIS = [
    os.path.join(RAIZ, 'README.md'),
    os.path.join(RAIZ, '.claude-plugin', 'marketplace.json'),
    os.path.join(PLUGIN, 'README.md'),
    os.path.join(PLUGIN, 'manual.html'),
    os.path.join(PLUGIN, '.claude-plugin', 'plugin.json'),
]
for f in ESSENCIAIS:
    if not os.path.isfile(f):
        erro('ficheiro essencial em falta: %s' % rel(f))

# ---------------------------------------------------------------------------
# 2. JSON válido e consistente
# ---------------------------------------------------------------------------
marketplace = None
plugin = None
try:
    with open(os.path.join(RAIZ, '.claude-plugin', 'marketplace.json'), encoding='utf-8') as fh:
        marketplace = json.load(fh)
except Exception as e:
    erro('marketplace.json inválido: %s' % e)

try:
    with open(os.path.join(PLUGIN, '.claude-plugin', 'plugin.json'), encoding='utf-8') as fh:
        plugin = json.load(fh)
except Exception as e:
    erro('plugin.json inválido: %s' % e)

if marketplace and plugin:
    entradas = marketplace.get('plugins', [])
    nomes = [p.get('name') for p in entradas]
    if plugin.get('name') not in nomes:
        erro('plugin.json declara name=%r mas marketplace.json não tem essa entrada em "plugins"' % plugin.get('name'))
    for p in entradas:
        origem = p.get('source', '')
        caminho_origem = os.path.normpath(os.path.join(RAIZ, origem))
        if not os.path.isdir(caminho_origem):
            erro('marketplace.json aponta "source": %r, mas a pasta não existe' % origem)

# ---------------------------------------------------------------------------
# 3. Comandos e skills esperados
# ---------------------------------------------------------------------------
COMANDOS_ESPERADOS = ['contrato', 'editor', 'followup', 'proposta', 'prospectar',
                      'publicar', 'redesenhar', 'respostas', 'setup',
                      # MVP Comercial 1
                      'preparar-chamada', 'registar-chamada', 'selecionar-ronda',
                      'relatorio-ronda', 'criar-conceito', 'aprovar-conceito',
                      'aprovar-demo', 'criar-site', 'auditar-site']
SKILLS_ESPERADAS = ['contrato-servico', 'dashboard-leads', 'deploy-hostinger',
                    'proposta-email', 'prospeccao-maps', 'redesign-premium',
                    # MVP Comercial 1
                    'scoring-oportunidade', 'portao-producao', 'cold-call',
                    'rondas-comerciais', 'conceito-rapido', 'seo-aeo-geo',
                    # Fase 1 — Fundação multinicho + multilocalidade (Tomar-Coimbra)
                    'deduplicacao-leads']

pasta_comandos = os.path.join(PLUGIN, 'commands')
pasta_skills = os.path.join(PLUGIN, 'skills')

for nome in COMANDOS_ESPERADOS:
    caminho = os.path.join(pasta_comandos, nome + '.md')
    if not os.path.isfile(caminho):
        erro('comando esperado em falta: commands/%s.md' % nome)

for nome in SKILLS_ESPERADAS:
    caminho = os.path.join(pasta_skills, nome, 'SKILL.md')
    if not os.path.isfile(caminho):
        erro('skill esperada em falta: skills/%s/SKILL.md' % nome)

# ---------------------------------------------------------------------------
# 4. Cada comando que refere uma skill aponta para uma skill que existe
# ---------------------------------------------------------------------------
skills_existentes = set()
if os.path.isdir(pasta_skills):
    skills_existentes = {d for d in os.listdir(pasta_skills)
                          if os.path.isfile(os.path.join(pasta_skills, d, 'SKILL.md'))}

if os.path.isdir(pasta_comandos):
    for ficheiro in sorted(os.listdir(pasta_comandos)):
        if not ficheiro.endswith('.md'):
            continue
        caminho = os.path.join(pasta_comandos, ficheiro)
        texto = open(caminho, encoding='utf-8').read()
        for m in re.finditer(r'skill `([a-z0-9\-]+)`', texto):
            nome_skill = m.group(1)
            if nome_skill not in skills_existentes:
                erro('commands/%s refere a skill `%s`, que não existe em skills/' % (ficheiro, nome_skill))

# ---------------------------------------------------------------------------
# 5. Cada skill que refere um ficheiro em references/ aponta para um ficheiro
#    que existe nessa mesma skill
# ---------------------------------------------------------------------------
if os.path.isdir(pasta_skills):
    for nome_skill in sorted(os.listdir(pasta_skills)):
        skill_md = os.path.join(pasta_skills, nome_skill, 'SKILL.md')
        if not os.path.isfile(skill_md):
            continue
        texto = open(skill_md, encoding='utf-8').read()

        # nome: no frontmatter deve bater com o nome da pasta
        m_nome = re.search(r'^name:\s*(\S+)', texto, re.MULTILINE)
        if m_nome and m_nome.group(1) != nome_skill:
            erro('skills/%s/SKILL.md declara name: %s, diferente do nome da pasta' % (nome_skill, m_nome.group(1)))
        elif not m_nome:
            aviso('skills/%s/SKILL.md não tem campo "name:" no frontmatter' % nome_skill)

        for m in re.finditer(r'references/([A-Za-z0-9_.\-]+)', texto):
            ficheiro_ref = m.group(1)
            caminho_ref = os.path.join(pasta_skills, nome_skill, 'references', ficheiro_ref)
            if not os.path.isfile(caminho_ref):
                erro('skills/%s/SKILL.md refere references/%s, que não existe' % (nome_skill, ficheiro_ref))

# ---------------------------------------------------------------------------
# 6. Links relativos estáticos em HTML apontam para ficheiros existentes
# ---------------------------------------------------------------------------
def eh_link_estatico(valor):
    if not valor or valor.startswith(('http://', 'https://', 'mailto:', 'tel:', '#', 'data:', 'javascript:')):
        return False
    if '[' in valor or '__' in valor or '{{' in valor:
        return False  # placeholder dinâmico, não um ficheiro real
    if "'" in valor or '+' in valor:
        return False  # concatenação JavaScript embutida no HTML (ex.: '+pg+'), não um link real
    return True


for pasta_atual, _dirs, ficheiros in os.walk(PLUGIN):
    for nome_ficheiro in ficheiros:
        if not nome_ficheiro.endswith('.html'):
            continue
        caminho_html = os.path.join(pasta_atual, nome_ficheiro)
        texto = open(caminho_html, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'(?:href|src)="([^"]+)"', texto):
            valor = m.group(1)
            if not eh_link_estatico(valor):
                continue
            caminho_alvo = os.path.normpath(os.path.join(pasta_atual, valor))
            if not os.path.isfile(caminho_alvo):
                aviso('%s: link relativo "%s" não aponta para um ficheiro existente' % (rel(caminho_html), valor))

# ---------------------------------------------------------------------------
# 7. Placeholders {{...}} do contrato-template.html documentados
# ---------------------------------------------------------------------------
contrato_template = os.path.join(pasta_skills, 'contrato-servico', 'references', 'contrato-template.html')
if os.path.isfile(contrato_template):
    texto = open(contrato_template, encoding='utf-8').read()
    corpo, _, rodape = texto.partition('<!--\nPLACEHOLDERS OBRIGAT')
    usados = set(re.findall(r'\{\{([A-Z_]+)\}\}', corpo)) - {'PLACEHOLDERS'}
    documentados = set(re.findall(r'\b([A-Z][A-Z_]+)\b', rodape))
    nao_documentados = sorted(usados - documentados)
    if nao_documentados:
        aviso('contrato-template.html usa {{%s}} mas não está na lista "PLACEHOLDERS OBRIGATÓRIOS" do rodapé'
              % '}}, {{'.join(nao_documentados))

# ---------------------------------------------------------------------------
# 8. Referências antigas/inconsistentes
# ---------------------------------------------------------------------------
# Ficheiros onde é ESPERADO e correto mencionar termos antigos (histórico,
# migração de compatibilidade, ou este próprio validador).
ALLOWLIST_TERMOS_ANTIGOS = {
    rel(os.path.join(RAIZ, 'CHANGELOG.md')),
    rel(os.path.join(RAIZ, 'SECURITY.md')),
    rel(os.path.join(RAIZ, 'README.md')),
    rel(os.path.join(PLUGIN, 'README.md')),
    rel(os.path.join(PLUGIN, 'manual.html')),
    rel(os.path.join(pasta_skills, 'dashboard-leads', 'references', 'dashboard-server.py')),
    rel(os.path.join(pasta_skills, 'dashboard-leads', 'references', 'dashboard-template.html')),
    rel(os.path.join(pasta_skills, 'deploy-hostinger', 'references', 'publicar-agora.sh')),
    rel(os.path.join(RAIZ, 'docs', 'macos-publicador.md')),
    rel(os.path.abspath(__file__)),
}

# padrão -> (regex, sensível a maiúsculas?)
PADROES_ANTIGOS = [
    ('username GitHub errado (afonsonunes)', re.compile(r'afonsonunes(?!03)'), True),
    ('HostGator', re.compile(r'hostgator', re.IGNORECASE), False),
    ('deploy-hostgator', re.compile(r'deploy-hostgator', re.IGNORECASE), False),
    ('cPanel', re.compile(r'cpanel', re.IGNORECASE), False),
    ('CPF/CNPJ', re.compile(r'\bcpf\b|\bcnpj\b', re.IGNORECASE), False),
    ('R$ (real brasileiro)', re.compile(r'R\$'), True),
    ('pt-BR', re.compile(r'pt-BR'), True),
    ('prefixo brasileiro +55', re.compile(r'\+55\b|55DDD', re.IGNORECASE), False),
    ('registro.br', re.compile(r'registro\.br', re.IGNORECASE), False),
    ('.com.br', re.compile(r'\.com\.br', re.IGNORECASE), False),
]

IGNORAR_DIRS = {'.git', 'node_modules', '__pycache__', 'sites'}
EXT_TEXTO = {'.md', '.html', '.py', '.ps1', '.bat', '.vbs', '.sh', '.json', '.txt', ''}

for pasta_atual, dirs, ficheiros in os.walk(RAIZ):
    dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS]
    for nome_ficheiro in ficheiros:
        caminho = os.path.join(pasta_atual, nome_ficheiro)
        caminho_relativo = rel(caminho)
        _, ext = os.path.splitext(nome_ficheiro)
        if ext not in EXT_TEXTO:
            continue
        if caminho_relativo in ALLOWLIST_TERMOS_ANTIGOS:
            continue
        try:
            texto = open(caminho, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        for nome_termo, padrao, _sensivel in PADROES_ANTIGOS:
            if padrao.search(texto):
                erro('%s: contém referência antiga/inconsistente (%s)' % (caminho_relativo, nome_termo))

# ---------------------------------------------------------------------------
# Relatório final
# ---------------------------------------------------------------------------
print('Validação estrutural do Harteg Prospector')
print('=' * 50)
print('Ficheiros verificados a partir de: %s' % RAIZ)
print()

if avisos:
    print('AVISOS (%d):' % len(avisos))
    for a in avisos:
        print('  ⚠ ' + a)
    print()

if erros:
    print('ERROS (%d):' % len(erros))
    for e in erros:
        print('  ✗ ' + e)
    print()
    print('RESULTADO: FALHOU')
    sys.exit(1)

print('RESULTADO: OK (%d avisos, 0 erros)' % len(avisos))
sys.exit(0)
