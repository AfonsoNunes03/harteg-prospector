#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harteg Prospector — servidor local do dashboard (SQLite). Sem dependências: só Python padrão.
Uso: python dashboard-server.py  (ou duplo clique em iniciar-dashboard.bat)
Abre em http://localhost:8765 — edições, eliminações e drag&drop guardam no prospector.db"""
import json, sqlite3, os, sys, shutil, webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PASTA = os.path.dirname(os.path.abspath(__file__))
os.chdir(PASTA)
DB = os.path.join(PASTA, 'prospector.db')
CONFIG = os.path.join(PASTA, 'prospector-config.json')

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

PORTA = 8765
SCHEMA_VERSAO = 2  # v1 = schema original; v2 = MVP Comercial 1 (prospeção/scoring/rondas/conceito/produção)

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

CAMPOS = ['slug','nome','nicho','cidade','nota','avaliacoes','email','telefone','whatsapp',
          'siteAntigo','motivo','status','urlNova','dataProposta','valor','obs',
          'contratoStatus','contratoEm','manutencao','pago','docCliente','endCliente'
          ] + [c for c, _ in COLUNAS_MVP1]


def colunas_existentes(c):
    return {linha[1] for linha in c.execute('PRAGMA table_info(leads)').fetchall()}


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

    existentes = colunas_existentes(c)
    precisa_migrar_mvp1 = any(col not in existentes for col, _ in COLUNAS_MVP1)
    if precisa_migrar_mvp1 and ja_existia:
        # backup antes de qualquer ALTER TABLE — reversível: basta repor este ficheiro.
        c.close()
        fazer_backup(DB)
        c = sqlite3.connect(DB)

    for col, tipo in [('contratoStatus',"TEXT DEFAULT 'pendente'"),('contratoEm','TEXT'),('manutencao','REAL'),
                      ('pago','INTEGER DEFAULT 0'),('docCliente','TEXT'),('endCliente','TEXT')] + COLUNAS_MVP1:
        try: c.execute('ALTER TABLE leads ADD COLUMN %s %s' % (col, tipo))
        except sqlite3.OperationalError: pass  # coluna já existe — migração idempotente

    # backfill idempotente (created_at não pode ter default de função — ver COLUNAS_MVP1)
    c.execute("UPDATE leads SET created_at = COALESCE(created_at, atualizado, datetime('now','localtime')) WHERE created_at IS NULL")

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
            return self._json(200, rows)
        if self.path in ('/', ''):
            self.path = '/dashboard.html'
        return SimpleHTTPRequestHandler.do_GET(self)
    def do_POST(self):
        if self.path.split('?')[0] == '/api/leads':
            l = self._corpo(); c = conexao()
            c.execute('INSERT OR REPLACE INTO leads (%s) VALUES (%s)' % (','.join(CAMPOS), ','.join('?'*len(CAMPOS))),
                      [l.get(k) for k in CAMPOS])
            c.commit(); c.close(); return self._json(200, {'ok': True})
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
