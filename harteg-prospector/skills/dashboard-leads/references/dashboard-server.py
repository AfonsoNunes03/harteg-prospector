#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harteg Prospector — servidor local do dashboard (SQLite). Sem dependências: só Python padrão.
Uso: python dashboard-server.py  (ou duplo clique em iniciar-dashboard.bat)
Abre em http://localhost:8765 — edições, eliminações e drag&drop guardam no prospector.db"""
import json, sqlite3, os, sys, shutil, unicodedata, webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PASTA = os.path.dirname(os.path.abspath(__file__))
os.chdir(PASTA)
DB = os.path.join(PASTA, 'prospector.db')
CONFIG = os.path.join(PASTA, 'prospector-config.json')

# Catálogos de nichos/localidades (secções 3, 5 e 6 do briefing multinicho Tomar-Coimbra):
# ficheiro semente versionado (curado, entregue com o plugin) + overlay local gitignored
# (só descobertas automáticas do scraping). O scraping NUNCA escreve na semente.
NICHOS_SEED = os.path.join(PASTA, 'nichos-catalogo.json')
NICHOS_LOCAL = os.path.join(PASTA, 'nichos-catalogo.local.json')
LOCALIDADES_SEED = os.path.join(PASTA, 'localidades-catalogo.json')
LOCALIDADES_LOCAL = os.path.join(PASTA, 'localidades-catalogo.local.json')

def ler_config():
    try: return json.load(open(CONFIG, encoding='utf-8'))
    except Exception: return {}

def obter_bloco_hostinger(cfg):
    """Lê o bloco de hospedagem: primeiro a chave atual 'hostinger'; se não
    existir, cai para a chave legada 'hostgator' (usada antes do rebrand para
    Hostinger) apenas para LEITURA. Nunca escreve, migra ou apaga a chave
    antiga automaticamente — isso ficaria a cargo do utilizador ao correr
    /setup de novo, que grava sempre em 'hostinger'.
    Devolve (dados, legado) em que 'legado' indica se os dados vieram da
    chave antiga."""
    if 'hostinger' in cfg:
        return dict(cfg.get('hostinger') or {}), False
    if 'hostgator' in cfg:
        return dict(cfg.get('hostgator') or {}), True
    return {}, False

def _ler_json(caminho, padrao):
    try: return json.load(open(caminho, encoding='utf-8'))
    except Exception: return padrao

def _gravar_json(caminho, dados):
    json.dump(dados, open(caminho, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

def carregar_catalogo_nichos():
    """Junta a semente versionada com o overlay local (descobertas do scraping).
    Semente vence em empate de nome (case-insensitive); casing original preservado
    de quem primeiro definiu o nome. Devolve lista achatada [{nome,grupo,prioridade_comercial,origem}]."""
    semente = _ler_json(NICHOS_SEED, {'grupos': []})
    overlay = _ler_json(NICHOS_LOCAL, {'nichos': []})
    vistos = {}
    for grupo in semente.get('grupos', []):
        for n in grupo.get('nichos', []):
            vistos[n['nome'].strip().lower()] = {
                'nome': n['nome'], 'grupo': grupo.get('grupo'),
                'prioridade_comercial': n.get('prioridade_comercial') or 'A_VALIDAR', 'origem': 'catalogo',
            }
    for n in overlay.get('nichos', []):
        chave = (n.get('nome') or '').strip().lower()
        if chave and chave not in vistos:
            vistos[chave] = {
                'nome': n['nome'], 'grupo': n.get('grupo'),
                'prioridade_comercial': n.get('prioridade_comercial') or 'A_VALIDAR', 'origem': 'auto',
            }
    return list(vistos.values())

def atualizar_catalogo_nicho(nome):
    """Se `nome` ainda não estiver no catálogo (semente+overlay), acrescenta-o só ao
    overlay local — a semente curada nunca é escrita pelo scraping."""
    nome = (nome or '').strip()
    if not nome:
        return
    existentes = {n['nome'].strip().lower() for n in carregar_catalogo_nichos()}
    if nome.lower() in existentes:
        return
    overlay = _ler_json(NICHOS_LOCAL, {'nichos': []})
    overlay.setdefault('nichos', []).append({
        'nome': nome, 'grupo': None, 'prioridade_comercial': 'A_VALIDAR',
        'origem': 'auto', 'descoberto_em': datetime.now().isoformat(timespec='seconds'),
    })
    _gravar_json(NICHOS_LOCAL, overlay)

def carregar_catalogo_localidades():
    """Junta corredor prioritário + zona alargada + distritos (semente) com o overlay
    local. Devolve dict {'corredor':[...], 'alargada':[...], 'distritos':[...], 'outras':[...]}."""
    semente = _ler_json(LOCALIDADES_SEED, {'corredor_prioritario': [], 'zona_alargada': [], 'distritos_relevantes': []})
    overlay = _ler_json(LOCALIDADES_LOCAL, {'localidades': []})
    corredor = list(semente.get('corredor_prioritario', []))
    alargada = list(semente.get('zona_alargada', []))
    distritos = list(semente.get('distritos_relevantes', []))
    conhecidas = {n.strip().lower() for n in corredor + alargada}
    outras = []
    for n in overlay.get('localidades', []):
        nome = (n.get('nome') or '').strip()
        if nome and nome.lower() not in conhecidas:
            conhecidas.add(nome.lower())
            outras.append(nome)
    return {'corredor': corredor, 'alargada': alargada, 'distritos': distritos, 'outras': outras}

def _normalizar_para_ordenar(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode('ascii')
    return s.strip().lower()

def ordem_localidade(nome, catalogo=None):
    """Chave de ordenação: corredor Tomar-Coimbra primeiro (pela ordem do briefing),
    depois zona alargada, depois o resto por ordem alfabética (accent-insensitive)."""
    catalogo = catalogo or carregar_catalogo_localidades()
    chave = (nome or '').strip().lower()
    corredor = [c.lower() for c in catalogo['corredor']]
    alargada = [c.lower() for c in catalogo['alargada']]
    if chave in corredor:
        return (0, corredor.index(chave))
    if chave in alargada:
        return (1, alargada.index(chave))
    return (2, _normalizar_para_ordenar(nome))

def atualizar_catalogo_localidade(nome):
    """Acrescenta `nome` ao overlay local se ainda não estiver no corredor, na zona
    alargada, nem já registado como descoberta anterior."""
    nome = (nome or '').strip()
    if not nome:
        return
    catalogo = carregar_catalogo_localidades()
    conhecidas = {n.lower() for n in catalogo['corredor'] + catalogo['alargada'] + catalogo['outras']}
    if nome.lower() in conhecidas:
        return
    overlay = _ler_json(LOCALIDADES_LOCAL, {'localidades': []})
    overlay.setdefault('localidades', []).append({
        'nome': nome, 'origem': 'auto', 'descoberto_em': datetime.now().isoformat(timespec='seconds'),
    })
    _gravar_json(LOCALIDADES_LOCAL, overlay)

PORTA = 8765
SCHEMA_VERSAO = 4  # v1 = schema original; v2 = MVP Comercial 1; v3 = Fase 1 Fundação; v4 = Fase 2 Geração de sites via Kanban

# Colunas do MVP Comercial 1 — "campos equivalentes a" da secção 17 do briefing.
# 'atualizado' (já existente) cumpre o papel de updated_at; created_at é novo.
COLUNAS_MVP1 = [
    ('opportunity_type', 'TEXT'), ('has_website', 'INTEGER'), ('current_website_url', 'TEXT'),
    ('public_sources', 'TEXT'), ('social_profiles', 'TEXT'), ('recent_activity', 'INTEGER'),
    ('opportunity_score', 'INTEGER'), ('score_breakdown', 'TEXT'), ('data_confidence', 'TEXT'),
    ('qualification_reason', 'TEXT'), ('discard_reason', 'TEXT'), ('verified_at', 'TEXT'),
    ('human_review_required', 'INTEGER DEFAULT 0'),
    ('source_count', 'INTEGER DEFAULT 0'), ('estimated_work_minutes', 'REAL'), ('estimated_token_cost', 'REAL'),
    ('outreach_strategy', 'TEXT'), ('outreach_strategy_reason', 'TEXT'), ('production_level', "TEXT DEFAULT 'NENHUMA'"),
    ('batch_id', 'TEXT'), ('batch_priority', 'INTEGER'),
    ('decision_maker', 'TEXT'), ('call_status', "TEXT DEFAULT 'NAO_CONTACTADO'"), ('call_attempts', 'INTEGER DEFAULT 0'),
    ('last_call_at', 'TEXT'), ('last_contact_at', 'TEXT'), ('next_contact_at', 'TEXT'),
    ('interest_status', 'TEXT'), ('call_notes', 'TEXT'), ('preferred_contact_channel', 'TEXT'),
    ('concept_status', "TEXT DEFAULT 'nao_iniciado'"), ('concept_path', 'TEXT'), ('concept_approved', 'INTEGER DEFAULT 0'),
    ('demo_requested', 'INTEGER DEFAULT 0'), ('demo_approved', 'INTEGER DEFAULT 0'), ('demo_reason', 'TEXT'),
    ('crm_enabled', 'INTEGER DEFAULT 0'), ('chatbot_mode', "TEXT DEFAULT 'desativado'"), ('form_enabled', 'INTEGER DEFAULT 0'),
    ('analytics_enabled', 'INTEGER DEFAULT 0'), ('utm_enabled', 'INTEGER DEFAULT 0'),
    ('seo_score', 'INTEGER'), ('aeo_score', 'INTEGER'), ('geo_score', 'INTEGER'),
    ('audit_status', 'TEXT'), ('factual_review_status', 'TEXT'),
    ('human_approved', 'INTEGER DEFAULT 0'), ('human_override', 'INTEGER DEFAULT 0'), ('publication_consent', 'INTEGER DEFAULT 0'),
    ('product_plan', 'TEXT'), ('setup_value', 'REAL'), ('monthly_value', 'REAL'), ('technical_alerts', 'TEXT'),
    # SQLite recusa DEFAULT não-constante (datetime('now')) em ADD COLUMN quando a
    # tabela já tem linhas — por isso created_at entra sem default e é preenchido
    # por UPDATE logo a seguir (backfill idempotente, só afeta linhas ainda NULL).
    ('created_at', 'TEXT'),
]

# Colunas da Fase 1 — Fundação multinicho + multilocalidade (Tomar-Coimbra).
# concelho/distrito são novos e nullable: leads antigos ficam com NULL até serem
# reprospetados ou corrigidos manualmente (o resto da lógica usa sempre
# COALESCE(concelho, cidade) para não quebrar dados existentes). Os campos
# normalizados (*_normalizado, google_place_id) alimentam a deduplicação
# (skill deduplicacao-leads) — nunca são preenchidos "a olho".
COLUNAS_FASE1 = [
    ('concelho', 'TEXT'), ('distrito', 'TEXT'), ('morada', 'TEXT'),
    ('google_place_id', 'TEXT'),
    ('dominio_normalizado', 'TEXT'), ('telefone_normalizado', 'TEXT'),
    ('whatsapp_normalizado', 'TEXT'), ('email_normalizado', 'TEXT'), ('nome_normalizado', 'TEXT'),
    ('last_seen_at', 'TEXT'), ('fontes_deteccao', 'TEXT'),
    ('dedup_status', 'TEXT'), ('dedup_match_slug', 'TEXT'), ('dedup_match_motivo', 'TEXT'),
    ('dedup_reviewed', 'INTEGER DEFAULT 0'),
]

# Colunas da Fase 2 — Geração de sites via Kanban. `production_approved` é a segunda
# via de autorização do portão (a par de demo_approved/concept_approved/interest_status/
# outreach_strategy+human_approved/human_override já existentes) — ver
# skills/portao-producao/references/portao_producao.py.
COLUNAS_FASE2_LEADS = [
    ('production_approved', 'INTEGER DEFAULT 0'), ('approval_source', 'TEXT'),
    ('approval_date', 'TEXT'), ('approval_notes', 'TEXT'), ('approved_by', 'TEXT'),
]

# Colunas novas na tabela `sites` (Fase 1) para suportar o ciclo de vida completo do
# pedido de geração: auditoria (2 campos que /auditar-site já calculava mas nunca
# persistia em lado nenhum), validação responsiva manual (sem ferramentas automáticas —
# ver skill dashboard-leads/SKILL.md), e o comando exato mostrado/copiado no dashboard.
COLUNAS_FASE2_SITES = [
    ('accessibility_score', 'INTEGER'), ('performance_score', 'INTEGER'), ('audit_date', 'TEXT'),
    ('desktop_validated', 'INTEGER DEFAULT 0'), ('tablet_validated', 'INTEGER DEFAULT 0'), ('mobile_validated', 'INTEGER DEFAULT 0'),
    ('responsive_status', 'TEXT'), ('responsive_notes', 'TEXT'), ('responsive_validated_at', 'TEXT'),
    ('desktop_notes', 'TEXT'), ('tablet_notes', 'TEXT'), ('mobile_notes', 'TEXT'),
    ('request_command', 'TEXT'), ('noindex_confirmed', 'INTEGER DEFAULT 0'),
]

CAMPOS = ['slug','nome','nicho','cidade','nota','avaliacoes','email','telefone','whatsapp',
          'siteAntigo','motivo','status','urlNova','dataProposta','valor','obs',
          'contratoStatus','contratoEm','manutencao','pago','docCliente','endCliente'
          ] + [c for c, _ in COLUNAS_MVP1] + [c for c, _ in COLUNAS_FASE1] + [c for c, _ in COLUNAS_FASE2_LEADS]

# Colunas da tabela `sites` que podem ser atualizadas via PUT /api/sites/<id> — tudo
# exceto site_id/lead_id (chaves, nunca mudam depois de criadas) e created_at.
SITES_CAMPOS = [
    'client_name', 'niche', 'city', 'municipality', 'district', 'site_origin',
    'original_site_url', 'original_snapshot_path', 'current_site_path', 'preview_path',
    'editor_path', 'comparison_path', 'status', 'audit_status', 'seo_score', 'aeo_score',
    'geo_score', 'factuality_score',
] + [c for c, _ in COLUNAS_FASE2_SITES]


def colunas_existentes(c, tabela='leads'):
    return {linha[1] for linha in c.execute('PRAGMA table_info(%s)' % tabela).fetchall()}


def fazer_backup(caminho):
    """Copia o .db antes de uma migração de schema. Devolve o caminho do backup, ou None se não havia ficheiro."""
    if not os.path.exists(caminho):
        return None
    destino = caminho + '.bak-' + datetime.now().strftime('%Y%m%d%H%M%S')
    shutil.copy2(caminho, destino)
    return destino


def conexao():
    ja_existia = os.path.exists(DB)
    c = sqlite3.connect(DB)
    c.execute('''CREATE TABLE IF NOT EXISTS leads(
        slug TEXT PRIMARY KEY, nome TEXT, nicho TEXT, cidade TEXT, nota REAL, avaliacoes INTEGER,
        email TEXT, telefone TEXT, whatsapp TEXT, siteAntigo TEXT, motivo TEXT,
        status TEXT DEFAULT 'novo', urlNova TEXT, dataProposta TEXT, valor REAL, obs TEXT,
        contratoStatus TEXT DEFAULT 'pendente', contratoEm TEXT, manutencao REAL, pago INTEGER DEFAULT 0,
        atualizado TEXT DEFAULT (datetime('now','localtime')))''')
    c.execute('CREATE TABLE IF NOT EXISTS schema_info(versao INTEGER NOT NULL)')

    # Tabela de sites (Fase 1) — separada de `leads`, ligada por lead_id (= leads.slug,
    # referência lógica, sem PRAGMA foreign_keys — o resto do schema também não usa FK
    # enforcement). site_origin: 'NEW_SITE' | 'REDESIGN' | 'CONCEPT'. status/site_origin
    # ficam sem CHECK de propósito (permitiu à Fase 2 introduzir 'PENDING_GERACAO',
    # 'GERADO', etc. sem nova migração de schema — só colunas novas, nunca um CHECK).
    # Criada aqui, antes do cálculo das flags de migração, porque colunas_existentes()
    # precisa de encontrar a tabela já criada para poder inspecionar as suas colunas.
    c.execute('''CREATE TABLE IF NOT EXISTS sites(
        site_id INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id TEXT NOT NULL,
        client_name TEXT, niche TEXT, city TEXT, municipality TEXT, district TEXT,
        site_origin TEXT NOT NULL,
        original_site_url TEXT, original_snapshot_path TEXT, current_site_path TEXT,
        preview_path TEXT, editor_path TEXT, comparison_path TEXT,
        status TEXT NOT NULL DEFAULT 'DRAFT',
        audit_status TEXT, seo_score INTEGER, aeo_score INTEGER, geo_score INTEGER, factuality_score INTEGER,
        created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')), updated_at TEXT)''')

    existentes_leads = colunas_existentes(c, 'leads')
    existentes_sites = colunas_existentes(c, 'sites')
    precisa_migrar_mvp1 = any(col not in existentes_leads for col, _ in COLUNAS_MVP1)
    precisa_migrar_fase1 = any(col not in existentes_leads for col, _ in COLUNAS_FASE1)
    precisa_migrar_fase2_leads = any(col not in existentes_leads for col, _ in COLUNAS_FASE2_LEADS)
    precisa_migrar_fase2_sites = any(col not in existentes_sites for col, _ in COLUNAS_FASE2_SITES)
    if (precisa_migrar_mvp1 or precisa_migrar_fase1 or precisa_migrar_fase2_leads or precisa_migrar_fase2_sites) and ja_existia:
        # backup antes de qualquer ALTER TABLE — reversível: basta repor este ficheiro.
        # uma única cópia mesmo que várias migrações disparem na mesma execução.
        c.close()
        fazer_backup(DB)
        c = sqlite3.connect(DB)

    for col, tipo in [('contratoStatus',"TEXT DEFAULT 'pendente'"),('contratoEm','TEXT'),('manutencao','REAL'),
                      ('pago','INTEGER DEFAULT 0'),('docCliente','TEXT'),('endCliente','TEXT')
                      ] + COLUNAS_MVP1 + COLUNAS_FASE1 + COLUNAS_FASE2_LEADS:
        try: c.execute('ALTER TABLE leads ADD COLUMN %s %s' % (col, tipo))
        except sqlite3.OperationalError: pass  # coluna já existe — migração idempotente

    for col, tipo in COLUNAS_FASE2_SITES:
        try: c.execute('ALTER TABLE sites ADD COLUMN %s %s' % (col, tipo))
        except sqlite3.OperationalError: pass  # coluna já existe — migração idempotente

    # backfill idempotente (created_at não pode ter default de função — ver COLUNAS_MVP1)
    c.execute("UPDATE leads SET created_at = COALESCE(created_at, atualizado, datetime('now','localtime')) WHERE created_at IS NULL")

    # google_place_id é o único identificador com unicidade forçada a nível de BD — é o
    # único sinal genuinamente 1:1 com um negócio real do Google Maps. Domínio/telefone/
    # e-mail ficam de propósito sem constraint (uma filial pode partilhar um telefone
    # central legítimo — ver skill deduplicacao-leads).
    c.execute('''CREATE UNIQUE INDEX IF NOT EXISTS idx_leads_place_id
        ON leads(google_place_id) WHERE google_place_id IS NOT NULL''')

    # Impede um segundo pedido de geração pendente para o mesmo lead+origem — usado pela
    # Fase 2 (botão "Gerar site"/"Redesenhar site", ver criar_pedido_site()).
    c.execute('''CREATE UNIQUE INDEX IF NOT EXISTS idx_sites_lead_origin_pending
        ON sites(lead_id, site_origin) WHERE status='PENDING_GERACAO' ''')

    # Histórico de transições de estado de cada site/pedido (Fase 2) — uma linha por
    # mudança, nunca apagada nem sobrescrita. Ver registar_historico_site().
    c.execute('''CREATE TABLE IF NOT EXISTS sites_historico_estado(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        site_id INTEGER NOT NULL,
        estado_anterior TEXT, estado_novo TEXT NOT NULL,
        criado_em TEXT NOT NULL DEFAULT (datetime('now','localtime')),
        nota TEXT)''')

    # Fila de revisão de duplicados prováveis (Fase 1: só a tabela, sem UI ainda).
    c.execute('''CREATE TABLE IF NOT EXISTS leads_revisao_duplicados(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidato_json TEXT NOT NULL,
        match_slug TEXT, regra TEXT, confianca REAL,
        resultado TEXT NOT NULL,
        status_resolucao TEXT NOT NULL DEFAULT 'PENDENTE',
        resolvido_em TEXT,
        criado_em TEXT NOT NULL DEFAULT (datetime('now','localtime')))''')

    versao_atual = c.execute('SELECT versao FROM schema_info').fetchone()
    if versao_atual is None:
        c.execute('INSERT INTO schema_info(versao) VALUES (?)', (SCHEMA_VERSAO,))
    elif versao_atual[0] != SCHEMA_VERSAO:
        c.execute('UPDATE schema_info SET versao=?', (SCHEMA_VERSAO,))
    c.commit()
    return c

def importar_snapshot():
    """Primeira execução sem base de dados: importa os leads incorporados no dashboard.html."""
    try:
        html = open(os.path.join(PASTA, 'dashboard.html'), encoding='utf-8').read()
        ini = html.index('<script id="dados" type="application/json">') + len('<script id="dados" type="application/json">')
        fim = html.index('</script>', ini)
        dados = json.loads(html[ini:fim])
        c = conexao()
        for l in dados.get('leads', []):
            c.execute('INSERT OR IGNORE INTO leads (%s) VALUES (%s)' % (','.join(CAMPOS), ','.join('?'*len(CAMPOS))),
                      [l.get(k) for k in CAMPOS])
        c.commit(); c.close()
        print('Snapshot importado do dashboard.html para o prospector.db')
    except Exception as e:
        print('(sem snapshot para importar: %s)' % e)

# Rede de segurança server-side da deduplicação (secção 9 do briefing): a skill
# deduplicacao-leads é opcional — instalações antigas sem essa pasta continuam a
# funcionar normalmente, só sem esta verificação extra (a verificação principal
# continua a ser feita pelo LLM em /prospectar, ver skill prospeccao-maps).
try:
    import importlib.util as _ilu
    _dedup_py = os.path.join(PASTA, '..', '..', 'deduplicacao-leads', 'references', 'dedup.py')
    _spec = _ilu.spec_from_file_location('dedup_leads', _dedup_py)
    dedup = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(dedup)
except Exception:
    dedup = None

# Portão de produção (Fase 2): mesmo padrão defensivo de import da linha anterior —
# reutiliza avaliar_portao() em vez de reimplementar a lógica de autorização em JS
# (o dashboard nunca decide sozinho se um lead pode avançar para produção).
try:
    _portao_py = os.path.join(PASTA, '..', '..', 'portao-producao', 'references', 'portao_producao.py')
    _spec_portao = _ilu.spec_from_file_location('portao_producao_mod', _portao_py)
    portao = _ilu.module_from_spec(_spec_portao)
    _spec_portao.loader.exec_module(portao)
except Exception:
    portao = None

def _avaliar_portao_seguro(lead_dict):
    if portao is None:
        return {'autorizado': False, 'motivo': 'módulo portao-producao indisponível', 'recomendacao': None}
    return portao.avaliar_portao(lead_dict)

def _mapear_candidato(l):
    return {
        'nome': l.get('nome'), 'morada': l.get('morada'),
        'concelho': l.get('concelho') or l.get('cidade'), 'cidade': l.get('cidade'),
        'google_place_id': l.get('google_place_id'),
        'dominio': l.get('dominio_normalizado') or l.get('siteAntigo') or l.get('current_website_url'),
        'telefone': l.get('telefone'), 'whatsapp': l.get('whatsapp'), 'email': l.get('email'),
    }

def _mesclar_em_lead_existente(c, match_slug, l):
    """DUPLICADO_EXATO: nunca cria uma linha nova — só preenche campos vazios do lead
    já existente (COALESCE a nível de aplicação), regista last_seen_at e acrescenta a
    fonte de deteção, preservando o histórico do lead original."""
    c.row_factory = sqlite3.Row
    atual = c.execute('SELECT * FROM leads WHERE slug=?', (match_slug,)).fetchone()
    c.row_factory = None
    if atual is None:
        return
    atual = dict(atual)
    sets, vals = [], []
    for k in CAMPOS:
        if k == 'slug':
            continue
        vazio = atual.get(k) in (None, '')
        novo_v = l.get(k)
        if vazio and novo_v not in (None, ''):
            sets.append('%s=?' % k); vals.append(novo_v)
    try:
        fontes = json.loads(atual.get('fontes_deteccao') or '[]')
    except Exception:
        fontes = []
    fonte_nova = l.get('batch_id') or ('reprospecao-%s' % datetime.now().strftime('%Y%m%d'))
    if fonte_nova not in fontes:
        fontes.append(fonte_nova)
    sets.append('fontes_deteccao=?'); vals.append(json.dumps(fontes, ensure_ascii=False))
    sets.append("last_seen_at=datetime('now','localtime')")
    sets.append("atualizado=datetime('now','localtime')")
    vals.append(match_slug)
    c.execute('UPDATE leads SET %s WHERE slug=?' % ','.join(sets), vals)

# Vocabulário completo do ciclo de vida de um pedido/site (Fase 2). Sem CHECK a nível
# de BD (mesma convenção do resto do schema) — esta lista é só documentação/UI (o
# dropdown de estado no painel do dashboard usa exatamente estes valores).
ESTADOS_SITE = ['PENDING_GERACAO', 'EM_GERACAO', 'GERADO', 'FALHOU', 'CANCELADO', 'EM_EDICAO',
                'EM_AUDITORIA', 'RESPONSIVIDADE_PENDENTE', 'RESPONSIVIDADE_FALHOU', 'DEMO_PRONTA',
                'ENVIADO_AO_CLIENTE', 'APROVADO_PELO_CLIENTE', 'PUBLICADO']


def registar_historico_site(c, site_id, estado_anterior, estado_novo, nota=None):
    c.execute('INSERT INTO sites_historico_estado(site_id, estado_anterior, estado_novo, nota) VALUES (?,?,?,?)',
              (site_id, estado_anterior, estado_novo, nota))


def criar_pedido_site(c, lead_id, site_origin):
    """Cria um pedido de geração/redesign persistente (tabela `sites`, status
    PENDING_GERACAO) depois de validar dados mínimos, o portão de produção, e a
    ausência de pedidos/sites duplicados para o mesmo lead+origem. NUNCA invoca o
    Claude Code — só prepara o comando exato para o utilizador copiar e correr
    manualmente (ver request_command no registo devolvido).

    Devolve sempre {'ok': bool, ...} — nunca levanta exceção nem depende de código
    de erro HTTP para comunicar bloqueio (mesma convenção de portao_producao.py:
    o motivo vai sempre no próprio JSON)."""
    c.row_factory = sqlite3.Row
    lead = c.execute('SELECT * FROM leads WHERE slug=?', (lead_id,)).fetchone()
    c.row_factory = None
    if lead is None:
        return {'ok': False, 'motivo': 'Lead "%s" não encontrado.' % lead_id, 'recomendacao': None}
    lead = dict(lead)

    em_falta = []
    if not lead.get('nome'): em_falta.append('nome')
    if not lead.get('nicho'): em_falta.append('nicho')
    if not (lead.get('email') or lead.get('telefone') or lead.get('whatsapp')): em_falta.append('contacto (email/telefone/whatsapp)')
    if not (lead.get('concelho') or lead.get('cidade')): em_falta.append('concelho/cidade')
    if em_falta:
        return {'ok': False, 'motivo': 'Dados mínimos em falta: %s.' % ', '.join(em_falta), 'recomendacao': None}

    decisao = _avaliar_portao_seguro(lead)
    if not decisao.get('autorizado'):
        return {'ok': False, 'motivo': decisao.get('motivo'), 'recomendacao': decisao.get('recomendacao')}

    pendente = c.execute(
        "SELECT site_id FROM sites WHERE lead_id=? AND site_origin=? AND status='PENDING_GERACAO'",
        (lead_id, site_origin)).fetchone()
    if pendente:
        return {'ok': False, 'motivo': 'Já existe um pedido pendente para este lead e esta origem.',
                'recomendacao': 'Abre o pedido existente em vez de criar outro.'}

    # Qualquer estado que não seja PENDING_GERACAO (já tratado acima), CANCELADO ou
    # FALHOU conta como "já existe um site" — bloqueia um novo pedido automático
    # (secção 15: só com confirmação humana, ou seja, cancelar o existente primeiro).
    ativo = c.execute(
        "SELECT site_id FROM sites WHERE lead_id=? AND site_origin=? AND status NOT IN ('PENDING_GERACAO','CANCELADO','FALHOU')",
        (lead_id, site_origin)).fetchone()
    if ativo:
        return {'ok': False, 'motivo': 'Já existe um site para este lead e esta origem.',
                'recomendacao': 'Cancela o site existente primeiro para pedir uma nova versão.'}

    request_command = ('/criar-site %s' % lead_id) if site_origin in ('NEW_SITE', 'CONCEPT') else ('/redesenhar %s' % lead_id)

    cursor = c.execute(
        'INSERT INTO sites(lead_id, client_name, niche, city, municipality, district, site_origin, status, request_command) '
        'VALUES (?,?,?,?,?,?,?,?,?)',
        (lead_id, lead.get('nome'), lead.get('nicho'), lead.get('cidade'), lead.get('concelho'), lead.get('distrito'),
         site_origin, 'PENDING_GERACAO', request_command))
    novo_id = cursor.lastrowid
    registar_historico_site(c, novo_id, None, 'PENDING_GERACAO', 'pedido criado via dashboard')
    c.commit()

    c.row_factory = sqlite3.Row
    novo = dict(c.execute('SELECT * FROM sites WHERE site_id=?', (novo_id,)).fetchone())
    c.row_factory = None
    return {'ok': True, 'site': novo}

class App(SimpleHTTPRequestHandler):
    def _json(self, code, obj):
        corpo = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers(); self.wfile.write(corpo)
    def _corpo(self):
        n = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(n).decode('utf-8')) if n else {}
    def do_GET(self):
        if self.path.split('?')[0] == '/api/config':
            cfg = ler_config()
            hg, legado = obter_bloco_hostinger(cfg)
            hg['senhaDefinida'] = bool(hg.get('senha'))
            hg.pop('senha', None)  # a palavra-passe NUNCA sai do ficheiro
            hg['configLegada'] = legado
            if legado:
                print('[aviso] prospector-config.json usa a chave antiga "hostgator" — corre /setup de novo para migrar para "hostinger".')
            return self._json(200, {'contratante': cfg.get('contratante', {}), 'hostinger': hg})
        if self.path.split('?')[0] == '/api/leads':
            c = conexao(); c.row_factory = sqlite3.Row
            rows = [dict(r) for r in c.execute('SELECT * FROM leads').fetchall()]; c.close()
            # Campo calculado (nunca gravado) — única fonte de verdade sobre se o
            # portão de produção autoriza este lead. O Kanban usa isto para decidir o
            # estado do botão "Gerar site"/"Redesenhar site" sem reimplementar a
            # lógica do portão em JavaScript (a decisão real é sempre reconfirmada,
            # autoritativamente, dentro de POST /api/sites/pedido).
            for r in rows:
                r['producao_autorizada'] = bool(_avaliar_portao_seguro(r).get('autorizado'))
            return self._json(200, rows)
        if self.path.split('?')[0] == '/api/sites':
            c = conexao(); c.row_factory = sqlite3.Row
            rows = [dict(r) for r in c.execute('SELECT * FROM sites ORDER BY site_id DESC').fetchall()]; c.close()
            return self._json(200, rows)
        if self.path.split('?')[0] == '/api/nichos':
            c = conexao()
            contagens = {}
            for nicho, n in c.execute(
                    "SELECT nicho, COUNT(*) FROM leads WHERE nicho IS NOT NULL AND nicho<>'' GROUP BY nicho COLLATE NOCASE").fetchall():
                contagens[nicho.strip().lower()] = (nicho, n)
            c.close()
            catalogo = carregar_catalogo_nichos()
            conhecidos = {n['nome'].strip().lower() for n in catalogo}
            for chave, (nome_real, _n) in contagens.items():
                if chave not in conhecidos:
                    catalogo.append({'nome': nome_real, 'grupo': None, 'prioridade_comercial': 'A_VALIDAR', 'origem': 'legado'})
            for item in catalogo:
                item['contagem'] = contagens.get(item['nome'].strip().lower(), (None, 0))[1]
            catalogo.sort(key=lambda n: ((n['grupo'] or 'zzz'), _normalizar_para_ordenar(n['nome'])))
            return self._json(200, catalogo)
        if self.path.split('?')[0] == '/api/localidades':
            c = conexao()
            contagens = {}
            for loc, n in c.execute(
                    "SELECT COALESCE(NULLIF(concelho,''), cidade) AS loc, COUNT(*) FROM leads "
                    "WHERE COALESCE(NULLIF(concelho,''), cidade) IS NOT NULL AND COALESCE(NULLIF(concelho,''), cidade)<>'' "
                    "GROUP BY loc COLLATE NOCASE").fetchall():
                contagens[loc.strip().lower()] = (loc, n)
            c.close()
            catalogo = carregar_catalogo_localidades()
            nomes = {}
            for nome in catalogo['corredor']:
                nomes[nome.strip().lower()] = (nome, 'prioritaria')
            for nome in catalogo['alargada']:
                nomes.setdefault(nome.strip().lower(), (nome, 'alargada'))
            for nome in catalogo['outras']:
                nomes.setdefault(nome.strip().lower(), (nome, 'outra'))
            for chave, (nome_real, _n) in contagens.items():
                nomes.setdefault(chave, (nome_real, 'outra'))
            resultado = [{'nome': nome, 'tipo': tipo, 'contagem': contagens.get(chave, (None, 0))[1]}
                         for chave, (nome, tipo) in nomes.items()]
            resultado.sort(key=lambda r: ordem_localidade(r['nome'], catalogo))
            return self._json(200, {'localidades': resultado, 'distritos': catalogo['distritos']})
        if self.path in ('/', ''):
            self.path = '/dashboard.html'
        return SimpleHTTPRequestHandler.do_GET(self)
    def do_POST(self):
        if self.path.split('?')[0] == '/api/leads':
            l = self._corpo(); c = conexao()
            slug = l.get('slug')
            ja_existe = bool(slug) and c.execute('SELECT 1 FROM leads WHERE slug=?', (slug,)).fetchone()
            # Dedup só corre para slugs genuinamente novos — nunca num update normal de um
            # lead já existente (evitaria falsos positivos contra o próprio registo).
            if not ja_existe and slug and dedup is not None:
                r = dedup.verificar_duplicado(_mapear_candidato(l), c)
                if r['resultado'] == 'DUPLICADO_EXATO' and r.get('match_slug'):
                    _mesclar_em_lead_existente(c, r['match_slug'], l)
                    c.commit(); c.close()
                    return self._json(200, {'ok': True, 'dedup': r})
                if r['resultado'] in ('DUPLICADO_PROVAVEL', 'NECESSITA_REVISAO'):
                    c.execute('INSERT INTO leads_revisao_duplicados(candidato_json, match_slug, regra, confianca, resultado) '
                              'VALUES (?,?,?,?,?)',
                              (json.dumps(l, ensure_ascii=False), r.get('match_slug'), r.get('regra'), r.get('confianca'), r['resultado']))
                    c.commit(); c.close()
                    return self._json(200, {'ok': True, 'dedup': r})
            c.execute('INSERT OR REPLACE INTO leads (%s) VALUES (%s)' % (','.join(CAMPOS), ','.join('?'*len(CAMPOS))),
                      [l.get(k) for k in CAMPOS])
            atualizar_catalogo_nicho(l.get('nicho'))
            atualizar_catalogo_localidade(l.get('concelho') or l.get('cidade'))
            c.commit(); c.close(); return self._json(200, {'ok': True})
        if self.path.split('?')[0] == '/api/sites/pedido':
            corpo = self._corpo()
            c = conexao()
            resultado = criar_pedido_site(c, corpo.get('lead_id'), corpo.get('site_origin'))
            c.close()
            # Sempre HTTP 200 — bloqueio/erro vai no corpo (ok:false), nunca no código
            # de estado (mesma convenção de portao_producao.py).
            return self._json(200, resultado)
        return self._json(404, {'erro': 'rota'})
    def do_PUT(self):
        if self.path.split('?')[0] == '/api/config':
            cfg = ler_config(); corpo = self._corpo()
            if 'contratante' in corpo or 'hostinger' in corpo:
                if 'contratante' in corpo:
                    ct = cfg.get('contratante', {})
                    ct.update({k: v for k, v in corpo['contratante'].items() if isinstance(v, str)})
                    cfg['contratante'] = ct
                if 'hostinger' in corpo:
                    hg = cfg.get('hostinger', {})
                    for k, v in corpo['hostinger'].items():
                        if not isinstance(v, str): continue
                        if k == 'senha' and v == '': continue  # em branco = mantém a atual
                        hg[k] = v
                    cfg['hostinger'] = hg
            else:  # compatibilidade: corpo simples = contratante
                ct = cfg.get('contratante', {})
                ct.update({k: v for k, v in corpo.items() if isinstance(v, str)})
                cfg['contratante'] = ct
            json.dump(cfg, open(CONFIG, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
            return self._json(200, {'ok': True})
        partes = self.path.split('?')[0].split('/')
        if len(partes) == 4 and partes[1] == 'api' and partes[2] == 'leads':
            slug, ch = partes[3], self._corpo()
            sets = [k for k in ch if k in CAMPOS and k != 'slug']
            if sets:
                c = conexao()
                c.execute('UPDATE leads SET %s, atualizado=datetime("now","localtime") WHERE slug=?' %
                          ','.join('%s=?' % k for k in sets), [ch[k] for k in sets] + [slug])
                c.commit(); c.close()
            return self._json(200, {'ok': True})
        if len(partes) == 4 and partes[1] == 'api' and partes[2] == 'sites':
            try: site_id = int(partes[3])
            except ValueError: return self._json(404, {'erro': 'rota'})
            ch = self._corpo()
            nota_historico = ch.pop('historico_nota', None)  # nunca é uma coluna — só a nota da transição
            sets = [k for k in ch if k in SITES_CAMPOS]
            if sets:
                c = conexao()
                estado_anterior = None
                if 'status' in sets:
                    linha = c.execute('SELECT status FROM sites WHERE site_id=?', (site_id,)).fetchone()
                    estado_anterior = linha[0] if linha else None
                c.execute('UPDATE sites SET %s, updated_at=datetime("now","localtime") WHERE site_id=?' %
                          ','.join('%s=?' % k for k in sets), [ch[k] for k in sets] + [site_id])
                if 'status' in sets and ch['status'] != estado_anterior:
                    registar_historico_site(c, site_id, estado_anterior, ch['status'], nota_historico)
                c.commit(); c.close()
            return self._json(200, {'ok': True})
        return self._json(404, {'erro': 'rota'})
    def do_DELETE(self):
        partes = self.path.split('?')[0].split('/')
        if len(partes) == 4 and partes[1] == 'api' and partes[2] == 'leads':
            c = conexao(); c.execute('DELETE FROM leads WHERE slug=?', (partes[3],)); c.commit(); c.close()
            return self._json(200, {'ok': True})
        return self._json(404, {'erro': 'rota'})
    def log_message(self, *a): pass

if __name__ == '__main__':
    novo = not os.path.exists(DB)
    conexao().close()
    if novo: importar_snapshot()
    print('Harteg Prospector em execução em http://localhost:%d  (Ctrl+C para parar)' % PORTA)
    try: webbrowser.open('http://localhost:%d' % PORTA)
    except Exception: pass
    try: ThreadingHTTPServer(('127.0.0.1', PORTA), App).serve_forever()
    except KeyboardInterrupt: print('\nEncerrado.')
