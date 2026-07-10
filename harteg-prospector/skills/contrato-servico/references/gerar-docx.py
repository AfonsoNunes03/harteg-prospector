#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera o contrato .docx PROTEGIDO (somente leitura, com regiões editáveis para o cliente).
Uso: python3 gerar-docx.py dados.json saida.docx
dados.json: mesmas chaves do contrato-template.html (NOME_CLIENTE, VALOR, ... ) +
  "MANUTENCAO": true/false e "VALOR_MANUTENCAO" quando houver.
Campos que o CLIENTE preenche (regiões editáveis): NIF_CLIENTE, ENDERECO_CLIENTE (se vierem
como "(preencher)"), data e assinatura do primeiro contratante.

Em caso de erro de validação, o script imprime uma mensagem legível em
stderr (sem stacktrace nem dados sensíveis) e termina com exit code 1."""
import json, sys, os

CAMPOS_OBRIGATORIOS = [
    'NOME_CLIENTE', 'NOME_PRESTADOR', 'NIF_PRESTADOR', 'ENDERECO_PRESTADOR',
    'CIDADE_DISTRITO_CLIENTE', 'CIDADE_DISTRITO_PRESTADOR',
    'URL_SITE_ANTIGO', 'URL_PUBLICADA', 'VALOR', 'VALOR_EXTENSO',
    'FORMA_PAGAMENTO', 'PRAZO_ENTREGA', 'RODADAS_AJUSTES',
    'TEXTO_HOSPEDAGEM', 'CIDADE_FORO', 'CIDADE_ASSINATURA',
]
# NIF_CLIENTE e ENDERECO_CLIENTE são opcionais: se vierem vazios/ausentes,
# o documento gera uma região editável "(preencher)" para o cliente.


def erro(msg):
    print('ERRO: ' + msg, file=sys.stderr)
    sys.exit(1)


if len(sys.argv) != 3:
    erro('uso: python3 gerar-docx.py dados.json saida.docx')

caminho_dados, caminho_saida = sys.argv[1], sys.argv[2]

if not os.path.isfile(caminho_dados):
    erro('ficheiro de dados não encontrado: %s' % caminho_dados)

try:
    with open(caminho_dados, encoding='utf-8') as f_dados:
        d = json.load(f_dados)
except json.JSONDecodeError as e:
    erro('%s não é um JSON válido (linha %d, coluna %d): %s' % (caminho_dados, e.lineno, e.colno, e.msg))
except OSError:
    erro('não foi possível ler o ficheiro de dados: %s' % caminho_dados)

if not isinstance(d, dict):
    erro('%s tem de conter um objeto JSON (chave: valor), não uma lista ou valor simples.' % caminho_dados)

campos_em_falta = [c for c in CAMPOS_OBRIGATORIOS if not d.get(c)]
if d.get('MANUTENCAO') and not d.get('VALOR_MANUTENCAO'):
    campos_em_falta.append('VALOR_MANUTENCAO (obrigatório porque MANUTENCAO=true)')
if campos_em_falta:
    erro('faltam campos obrigatórios em %s: %s' % (caminho_dados, ', '.join(campos_em_falta)))

try:
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
except ImportError:
    erro('dependência "python-docx" não está instalada. Corre: pip install python-docx --break-system-packages')

PID = [100]

def par(doc, texto='', bold=False, center=False, size=11, antes=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(antes)
    p.paragraph_format.space_after = Pt(6)
    if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if texto:
        r = p.add_run(texto); r.bold = bold; r.font.size = Pt(size); r.font.name = 'Georgia'
    return p

def run(p, texto, bold=False, size=11):
    r = p.add_run(texto); r.bold = bold; r.font.size = Pt(size); r.font.name = 'Georgia'
    return r

def editavel(p, texto):
    """Insere um trecho que o cliente PODE editar (permStart/permEnd, grupo everyone)."""
    PID[0] += 1; pid = str(PID[0])
    ps = OxmlElement('w:permStart'); ps.set(qn('w:id'), pid); ps.set(qn('w:edGrp'), 'everyone')
    p._p.append(ps)
    r = run(p, texto); r.font.highlight_color = 7  # amarelo: mostra onde preencher
    pe = OxmlElement('w:permEnd'); pe.set(qn('w:id'), pid)
    p._p.append(pe)

def campo(p, valor, rotulo):
    """Se o valor veio '(preencher)', vira região editável; senão texto normal."""
    if 'preencher' in (valor or '').lower() or not valor:
        editavel(p, ' [' + rotulo + ': preencher aqui] ')
    else:
        run(p, valor)

doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(2.2); s.left_margin = s.right_margin = Cm(2.2)

par(doc, 'CONTRATO DE PRESTAÇÃO DE SERVIÇOS', bold=True, center=True, size=13)
par(doc, 'CRIAÇÃO E PUBLICAÇÃO DE PÁGINA NA INTERNET', bold=True, center=True, size=11)

p = par(doc); run(p, 'PRIMEIRO CONTRATANTE: ', bold=True); run(p, d['NOME_CLIENTE'] + ', titular do NIF ')
campo(p, d.get('NIF_CLIENTE'), 'NIF'); run(p, ', com morada em ')
campo(p, d.get('ENDERECO_CLIENTE'), 'morada'); run(p, ', ' + d['CIDADE_DISTRITO_CLIENTE'] + '.')

p = par(doc); run(p, 'SEGUNDO CONTRATANTE (PRESTADOR): ', bold=True)
run(p, '%s, titular do NIF %s, com morada em %s, %s.' % (d['NOME_PRESTADOR'], d['NIF_PRESTADOR'], d['ENDERECO_PRESTADOR'], d['CIDADE_DISTRITO_PRESTADOR']))

par(doc, 'As partes acima identificadas celebram o presente contrato de prestação de serviços, que se rege pelas cláusulas seguintes.')

def clausula(n, titulo, texto):
    par(doc, 'Cláusula %sª — %s' % (n, titulo), bold=True, antes=12)
    par(doc, texto)

clausula(1, 'Do objeto', 'O presente contrato tem por objeto a criação de uma nova versão da página na internet do PRIMEIRO CONTRATANTE (%s), incluindo: redesign completo do layout com manutenção da identidade visual (logótipo, cores e imagens fornecidas), redação melhorada do conteúdo existente, adaptação para dispositivos móveis e publicação da página no endereço %s.' % (d['URL_SITE_ANTIGO'], d['URL_PUBLICADA']))
clausula(2, 'Do valor e forma de pagamento', 'Pelos serviços descritos na Cláusula 1ª, o PRIMEIRO CONTRATANTE pagará ao PRESTADOR o valor total de %s € (%s), da seguinte forma: %s.' % (d['VALOR'], d['VALOR_EXTENSO'], d['FORMA_PAGAMENTO']))
clausula(3, 'Do prazo de entrega', 'A página na sua versão final será entregue e publicada em até %s a contar da assinatura deste contrato e do fornecimento, pelo PRIMEIRO CONTRATANTE, dos materiais e aprovações necessários. Está incluída %s ronda(s) de ajustes de texto e imagens após a entrega.' % (d['PRAZO_ENTREGA'], d['RODADAS_AJUSTES']))
n = 4
if d.get('MANUTENCAO'):
    clausula(4, 'Da manutenção mensal', 'O PRIMEIRO CONTRATANTE contrata ainda o serviço de manutenção mensal da página (hospedagem, pequenas atualizações de texto/imagens e suporte), pelo valor de %s € mensais, com vigência a partir da publicação e renovação automática mensal.' % d['VALOR_MANUTENCAO'])
    n = 5
clausula(n, 'Do conteúdo e responsabilidades', 'O PRIMEIRO CONTRATANTE declara ser titular ou possuir autorização de uso de todos os textos, imagens, logótipo e informações fornecidos, responsabilizando-se pela veracidade das informações profissionais divulgadas. O PRESTADOR compromete-se a não inserir na página informações não fornecidas ou não aprovadas pelo PRIMEIRO CONTRATANTE.')
clausula(n+1, 'Da hospedagem e domínio', d['TEXTO_HOSPEDAGEM'])
clausula(n+2, 'Da resolução do contrato', 'Este contrato pode ser resolvido por qualquer das partes mediante comunicação escrita. Em caso de resolução pelo PRIMEIRO CONTRATANTE após o início dos trabalhos, é devido o valor proporcional aos serviços já executados. Os serviços de manutenção mensal, quando contratados, podem ser cancelados por qualquer das partes com aviso prévio de 30 (trinta) dias.')
clausula(n+3, 'Do foro competente', 'Para dirimir quaisquer litígios emergentes deste contrato, as partes elegem o foro da comarca de %s, com renúncia expressa a qualquer outro.' % d['CIDADE_FORO'])

p = par(doc, antes=18); run(p, d['CIDADE_ASSINATURA'] + ', ')
editavel(p, ' [data] '); run(p, '.')

par(doc, '', antes=24)
p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = par(doc, antes=0); run(p, d['NOME_CLIENTE'] + ' — Primeiro Contratante  ', bold=True); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
editavel(p, ' [assine aqui] ')
p = par(doc, antes=18); run(p, '__________________________________________'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = par(doc, antes=0, center=True); run(p, d['NOME_PRESTADOR'] + ' — Prestador', bold=True)

par(doc, 'Este documento é uma minuta base gerada automaticamente. Recomenda-se a revisão por profissional jurídico antes da assinatura. Gerado pelo plugin Harteg Prospector.', size=8, antes=20)

# PROTEÇÃO: somente leitura, exceto as regiões permitidas acima
dp = OxmlElement('w:documentProtection')
dp.set(qn('w:edit'), 'readOnly'); dp.set(qn('w:enforcement'), '1')
doc.settings.element.append(dp)

try:
    doc.save(caminho_saida)
except OSError:
    erro('não foi possível gravar o ficheiro de saída: %s (confirma que a pasta existe)' % caminho_saida)

print('docx gerado:', caminho_saida)
