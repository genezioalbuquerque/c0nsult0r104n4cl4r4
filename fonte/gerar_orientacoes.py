"""Gera as orientações novas da Dra. Ana Clara Batista em docs/, no mesmo visual das outras
orientações (faixa dourada com a logo, cartões numerados, quadro de contato e card com a foto).

  orientacoes_aparelho_ortodontico_fixo.pdf   aparelho ortodôntico fixo
  orientacoes_aparelho_removivel.pdf          aparelho ortopédico ou removível e contenção removível
  orientacoes_clareamento_caseiro.pdf         clareamento caseiro supervisionado

Os textos não trazem protocolo nem medicação: o tempo de uso, o gel e o retorno ficam em linhas
para a Dra. preencher. No fim, o script imprime o mapa de coordenadas (FM.o) para o index.html.

Uso: python3 fonte/gerar_orientacoes.py   (rode antes python3 fonte/gerar_identidade.py)
"""
import io, json, os, sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
from reportlab.lib.colors import Color
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SAIDA = os.path.join(AQUI, 'saida')
sys.path.insert(0, AQUI)
from refazer_docs import imagem_stream  # mesma gravação leve da foto e da logo dos outros PDFs

IMAGENS = {(1150, 379): os.path.join(SAIDA, 'logo-docs.png'), (800, 859): os.path.join(SAIDA, 'foto-docs.png')}

NOME = 'Dra. Ana Clara Batista'
RODAPE = NOME + '  |  Cirurgiã-Dentista  |  CRO-RN 6746'
CONTATO = 'CONTATO: (84) 99627-0072'


def cor(r, g, b):
    return Color(r / 255, g / 255, b / 255)


NV = cor(164, 123, 37)     # bronze: faixas, títulos, números ímpares
GR = cor(125, 112, 90)     # texto e números pares
LT = cor(246, 240, 224)    # fundo dos cartões
LN = cor(226, 214, 184)    # linhas e textos claros da capa
CIRC = cor(201, 160, 64)   # círculos da capa
BR = Color(1, 1, 1)
HEX_NV = '#A47B25'

W, H = 595.2756, 841.8898
X0, CW = 56.69291, 481.8898          # margem esquerda e largura útil
NUM = 42.51969                       # coluna do número dos cartões
GAP = 7.937                          # espaço entre blocos
PISO = 56.7                          # o conteúdo não desce abaixo disto (2 cm do pé)


def estilo(nome, fonte, tam, lead, c):
    return ParagraphStyle(nome, fontName=fonte, fontSize=tam, leading=lead, textColor=c)


S_INTRO = estilo('intro', 'Helvetica', 10.4, 14.4, NV)
S_TIT = estilo('tit', 'Helvetica-Bold', 11.5, 15, NV)
S_CORPO = estilo('corpo', 'Helvetica', 9.6, 13.2, GR)
S_QUADRO = estilo('quadro', 'Helvetica-Bold', 11.5, 14, NV)
S_ROT = estilo('rot', 'Helvetica-Bold', 9.6, 13.2, NV)
S_CT_TIT = estilo('cttit', 'Helvetica-Bold', 12, 15, BR)
S_CT = estilo('ct', 'Helvetica', 8.8, 11.6, BR)
S_CT_AL = estilo('ctal', 'Helvetica-Bold', 9, 12, BR)
S_CT_FONE = estilo('ctfone', 'Helvetica-Bold', 10.5, 13.2, BR)
S_FOTO_TIT = estilo('ftit', 'Helvetica-Bold', 15, 19, NV)
S_ASS = estilo('ass', 'Helvetica-Bold', 9.4, 13.6, NV)


def par(txt, st, larg):
    p = Paragraph(txt.replace('<nv>', '<font color="%s"><b>' % HEX_NV).replace('</nv>', '</b></font>'), st)
    _, h = p.wrap(larg, 10000)
    return p, h


class Doc:
    def __init__(self, arq, d):
        self.d = d
        self.buf = io.BytesIO()
        self.c = canvas.Canvas(self.buf, pagesize=(W, H), invariant=1)  # mesmo arquivo a cada execução
        self.c.setTitle(d['titulo_pdf'])
        self.c.setAuthor(NOME)
        self.arq = arq
        self.mapa = []
        self.pag = 0

    # ---------- cabeçalhos e rodapé ----------
    def rodape(self):
        c = self.c
        c.setFillColor(NV); c.rect(0, 0, W, 31.1811, stroke=0, fill=1)
        c.setFillColor(BR); c.setFont('Helvetica', 8.5)
        c.drawString(56.69, 11.90551, RODAPE)
        c.drawRightString(538.58, 11.90551, '%d / 2' % (self.pag + 1))

    def capa(self):
        c, d = self.c, self.d
        c.setFillColor(NV); c.rect(0, 632.126, W, 209.7638, stroke=0, fill=1)
        c.saveState()
        p = c.beginPath(); p.rect(0, 632.126, W, 209.7638); c.clipPath(p, stroke=0, fill=0)
        c.setStrokeColor(CIRC); c.setLineWidth(1.2)
        for r in (85.0394, 130.3937, 175.748):
            c.circle(561.2598, 677.4803, r, stroke=1, fill=0)
        c.restoreState()
        c.setFillColor(GR); c.rect(0, 623.622, W, 8.503937, stroke=0, fill=1)
        c.drawImage(os.path.join(SAIDA, 'logo-docs.png'), 45.35433, 756.8504, 187.0866, 61.65724, mask='auto')
        c.saveState()        # o espaçamento entre letras vale só para a chamada
        t = c.beginText(56.69291, 728.5039); t.setFont('Helvetica', 9.5); t.setCharSpace(2.2)
        t.setFillColor(LN); t.textOut(d['chamada']); c.drawText(t)
        c.restoreState()
        c.setFillColor(BR); c.setFont('Helvetica-Bold', 28)
        for linha, y in zip(d['titulo'], (694.4882, 663.3071)):
            assert stringWidth(linha, 'Helvetica-Bold', 28) < 320, linha
            c.drawString(56.69291, y, linha)
        c.setFillColor(LN); c.setFont('Helvetica', 11)
        c.drawString(56.69291, 640.6299, d['subtitulo'])
        self.rodape()
        self.y = 598.1102

    def cabecalho(self):
        c = self.c
        c.setFillColor(NV); c.rect(0, 785.1969, W, 56.69291, stroke=0, fill=1)
        c.setFillColor(GR); c.rect(0, 779.5276, W, 5.669291, stroke=0, fill=1)
        c.drawImage(os.path.join(SAIDA, 'logo-docs.png'), 45.35433, 790.8661, 130.3937, 42.97323, mask='auto')
        c.setFillColor(BR); c.setFont('Helvetica-Bold', 11)
        c.drawRightString(538.58, 809.2913, self.d['titulo_pdf'])
        self.rodape()
        self.y = 754.0157

    def nova_pagina(self):
        self.c.showPage(); self.pag += 1; self.cabecalho()

    def cabe(self, h):
        assert self.y - h >= PISO, '%s: não cabe na página %d (faltam %.1f pt)' % (self.arq, self.pag + 1, PISO - (self.y - h))

    # ---------- blocos ----------
    def intro(self):
        p, h = par(self.d['intro'], S_INTRO, CW)
        p.drawOn(self.c, X0, self.y - h); self.y -= h + 8.504
        # Paciente / Data
        c, base = self.c, self.y - 22.68
        c.setFillColor(NV); c.setFont('Helvetica-Bold', 9.4)
        c.drawString(X0, base + 5.3, 'Paciente:'); c.drawString(X0 + 334.4882, base + 5.3, 'Data:')
        c.setStrokeColor(LN); c.setLineWidth(.7); c.setLineCap(1)
        c.line(X0 + 53.85827, base, X0 + 334.4882, base); c.line(X0 + 365.6693, base, X0 + CW, base)
        topo = H - (base + 5.3)
        self.mapa += [['pac', 0, round(X0 + 53.85827 + 1.45, 1), round(topo - .3, 1)],
                      ['data', 0, round(X0 + 365.6693 + 1.8, 1), round(topo - .3, 1)]]
        self.y = base - 9.921

    def cartao(self, n, tit, txt):
        lc = CW - NUM - 26
        pt, ht = par(tit, S_TIT, lc)
        pc, hc = par(txt, S_CORPO, lc)
        h = 7 + ht + 2 + hc + 8
        self.cabe(h)
        c, base = self.c, self.y - h
        c.setFillColor(NV if n % 2 else GR); c.rect(X0, base, NUM, h, stroke=0, fill=1)
        c.setFillColor(LT); c.rect(X0 + NUM, base, CW - NUM, h, stroke=0, fill=1)
        c.setFillColor(BR); c.setFont('Helvetica-Bold', 24)
        c.drawCentredString(X0 + NUM / 2, base + (h - 28) / 2 + 4, str(n))
        pc.drawOn(c, X0 + NUM + 13, base + 8)
        pt.drawOn(c, X0 + NUM + 13, base + 8 + hc + 2)
        self.y = base - GAP

    def quadro(self, tit, itens):
        larg = CW - 36 - 10
        pt, ht = par(tit, S_QUADRO, CW - 36)
        ps = [par(t, S_CORPO, larg) for t in itens]
        h = 9 + ht + 6 + sum(x[1] for x in ps) + 3 * (len(ps) - 1) + 6
        self.cabe(h)
        c, base = self.c, self.y - h
        c.setFillColor(LT); c.rect(X0, base, CW, h, stroke=0, fill=1)
        y = base + h - 9 - ht
        pt.drawOn(c, X0 + 18, y); y -= 6
        for p, hp in ps:
            y -= hp
            c.setFillColor(GR); c.setFont('Helvetica', 10); c.drawString(X0 + 18, y + hp - 9.6, '\u2022')
            p.drawOn(c, X0 + 28, y); y -= 3
        c.setStrokeColor(NV); c.setLineWidth(5); c.setLineCap(1); c.line(X0, base, X0, base + h)
        self.y = base - 20.7

    def registro(self, extras):
        """Linhas para escrever: rótulos extras (à mão), RETORNO e ORIENTAÇÕES ADICIONAIS (+2 linhas)."""
        rot = extras + ['RETORNO:', 'ORIENTAÇÕES ADICIONAIS:']
        n = len(rot) + 2
        h = 13.2 + 26.92913 * (n - 1) + 5.1 - 3.6
        self.cabe(h)
        c = self.c
        y = self.y - 13.2 + 3.6           # linha de base do primeiro rótulo
        for i in range(n):
            linha = y - 5.1
            c.setStrokeColor(LN); c.setLineWidth(.7); c.setLineCap(1)
            if i < len(rot):
                c.setFillColor(NV); c.setFont('Helvetica-Bold', 9.6); c.drawString(X0, y, rot[i])
                assert stringWidth(rot[i], 'Helvetica-Bold', 9.6) < 152, rot[i]
                c.line(X0 + 158.7402, linha, X0 + CW, linha)
                if rot[i] == 'RETORNO:':
                    self.mapa.append(['ret', 1, round(X0 + 158.7402 + 1.6, 1), round(H - y + .2, 1)])
                if rot[i].startswith('ORIENTA'):
                    self.mapa.append(['adic', 1, round(X0 + 158.7402 + 3.6, 1), round(H - y + .2, 1)])
            else:
                c.line(X0, linha, X0 + CW, linha)
                self.mapa.append(['adic%d' % (i - len(rot) + 2), 1, round(X0 + .3, 1), round(H - linha - 3.5, 1)])
            y -= 26.92913
        self.y = self.y - h - 10.0

    def contato(self, tit, esq, dir_, alerta):
        lc = 205
        pt, ht = par(tit, S_CT_TIT, CW - 36)
        col = [[par(t, S_CT, lc) for t in lado] for lado in (esq, dir_)]
        alt = [sum(x[1] for x in l) + 2.2 * (len(l) - 1) for l in col]
        pa, ha = par(alerta, S_CT_AL, CW - 36)
        pf, hf = par(CONTATO, S_CT_FONE, CW - 36)
        h = 10 + ht + 6 + max(alt) + 6 + ha + 6 + hf + 10
        self.cabe(h)
        c, base = self.c, self.y - h
        c.setFillColor(NV); c.rect(X0, base, CW, h, stroke=0, fill=1)
        y0 = base + h - 10 - ht
        pt.drawOn(c, X0 + 18, y0)
        for lado, x in zip(col, (X0 + 18, X0 + 258.9449)):
            y = y0 - 6
            for p, hp in lado:
                y -= hp
                c.setFillColor(BR); c.setFont('Helvetica', 10); c.drawString(x, y + hp - 8.8, '\u2022')
                p.drawOn(c, x + 10, y); y -= 2.2
        pf.drawOn(c, X0 + 18, base + 10)
        pa.drawOn(c, X0 + 18, base + 10 + hf + 6)
        c.setStrokeColor(GR); c.setLineWidth(5); c.setLineCap(1); c.line(X0, base, X0, base + h)
        self.y = base - 11.3

    def foto(self, tit, txt):
        larg = 310
        pt, ht = par(tit, S_FOTO_TIT, larg)
        pc, hc = par(txt, S_CORPO, larg)
        pa, ha = par(NOME + '<br/><font name="Helvetica" color="#7D705A">Cirurgiã-Dentista | CRO-RN 6746</font>', S_ASS, larg)
        h = 15.92 + ha + 9.92 + hc + 7.09 + ht + 15.92
        self.cabe(h)
        c, base = self.c, self.y - h
        c.setFillColor(LT); c.rect(X0, base, CW, h, stroke=0, fill=1)
        c.drawImage(os.path.join(SAIDA, 'foto-docs.png'), X0 + 4, base, 130.3937, 140.0714, mask='auto')
        xt = X0 + 153.7323
        pa.drawOn(c, xt, base + 15.92)
        pc.drawOn(c, xt, base + 15.92 + ha + 9.92)
        pt.drawOn(c, xt, base + 15.92 + ha + 9.92 + hc + 7.09)
        c.setStrokeColor(NV); c.setLineWidth(3); c.setLineCap(1); c.line(X0, base + h, X0 + CW, base + h)
        self.y = base

    # ---------- montagem ----------
    def gerar(self):
        d = self.d
        self.capa(); self.intro()
        for i, (t, x) in enumerate(d['pag1'], 1):
            self.cartao(i, t, x)
        self.sobra = [self.y + GAP - PISO]
        self.nova_pagina()
        n = len(d['pag1'])
        for i, (t, x) in enumerate(d['pag2'], n + 1):
            self.cartao(i, t, x)
        self.quadro(*d['quadro'])
        self.registro(d.get('extras', []))
        self.contato(*d['contato'])
        self.foto(*d['fim'])
        self.sobra.append(self.y - PISO)
        self.c.save()
        w = PdfWriter(clone_from=PdfReader(io.BytesIO(self.buf.getvalue())))
        feitos = {}
        for page in w.pages:   # foto em JPEG e logo com fundo limpo, como nos outros PDFs (arquivo leve)
            xo = page['/Resources'].get('/XObject') or {}
            for nome in list(xo.keys()):
                ref = xo.raw_get(nome)
                ob = ref.get_object()
                tam = (int(ob.get('/Width', 0)), int(ob.get('/Height', 0)))
                if ob.get('/Subtype') == '/Image' and tam in IMAGENS:
                    k = getattr(ref, 'idnum', id(ob))
                    if k not in feitos:
                        feitos[k] = imagem_stream(tam[0], tam[1], IMAGENS[tam], w)
                    xo[NameObject(nome)] = feitos[k]
            page.compress_content_streams()
        w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
        w.add_metadata({'/Producer': 'Consultorio Digital - ' + NOME, '/Author': NOME,
                        '/Title': d['titulo_pdf']})
        with open(os.path.join(RAIZ, 'docs', self.arq + '.pdf'), 'wb') as f:
            w.write(f)
        return self.mapa


# =====================================================================================
# TEXTOS (revisados pela Dra. antes de usar com pacientes)
# =====================================================================================
ORIENTACOES = {
    'fix': ('orientacoes_aparelho_ortodontico_fixo', {
        'titulo_pdf': 'Orientações para o aparelho fixo',
        'chamada': 'ORTODONTIA  |  GUIA DO PACIENTE',
        'titulo': ['Orientações para o', 'aparelho fixo'],
        'subtitulo': 'Cuidados para um tratamento confortável e eficiente',
        'intro': 'O tratamento ortodôntico é de longa duração, e o resultado depende <b>dos seus cuidados em '
                 'casa e da presença nas consultas de manutenção</b>. Leia com atenção e, em caso de dúvida, '
                 'fale com a cirurgiã-dentista.',
        'pag1': [
            ('Adaptação nos primeiros dias.',
             'Após a instalação e depois de cada manutenção, é normal sentir os dentes sensíveis ao mastigar '
             'e um leve incômodo. <b>Essa sensação costuma diminuir em poucos dias.</b> Nesse período, '
             'prefira alimentos macios.'),
            ('Feridas e aftas.',
             'No início, o aparelho pode machucar a parte de dentro dos lábios e das bochechas. Seque a peça '
             'que incomoda e <b>cubra-a com a cera ortodôntica</b>; a boca se adapta rapidamente. Se um fio '
             'estiver machucando, não tente cortá-lo nem dobrá-lo: entre em contato.'),
            ('Escove após todas as refeições.',
             'Escove os dentes, o aparelho e a gengiva <b>depois de cada refeição e antes de dormir</b>, com '
             'escova macia e creme dental com flúor. Use todos os dias a escova interdental entre os bráquetes '
             'e o fio dental com passa-fio. A sujeira acumulada causa manchas brancas, cáries e inflamação '
             'na gengiva.'),
            ('Cuidado com a alimentação.',
             'Evite alimentos <b>duros</b> (pipoca, amendoim, castanhas, gelo, torradas, rapadura) e '
             '<b>grudentos</b> (chiclete, bala de goma, caramelo). Corte em pedaços pequenos as frutas firmes '
             '(maçã, goiaba) e o pão francês, debulhe o milho e <b>mastigue com os dentes de trás</b>.'),
            ('Proteja o aparelho.',
             'Não use palito de dente, não roa unhas e não morda canetas, lápis ou outros objetos. <b>A quebra '
             'ou a soltura de bráquetes atrasa o tratamento.</b> Em esportes com risco de pancada no rosto, use '
             'protetor bucal, conforme orientação da cirurgiã-dentista.'),
        ],
        'pag2': [
            ('Elásticos e acessórios.',
             'Se forem indicados elásticos ou outros acessórios, use-os <b>exatamente como foi orientado</b> e '
             'troque-os nos horários combinados. Usar menos do que o indicado atrasa o resultado; usar mais '
             'não adianta o tratamento.'),
            ('Medicação somente com orientação.',
             'Em caso de desconforto, use <b>somente a medicação indicada pela cirurgiã-dentista</b>. Não se '
             'automedique: anti-inflamatórios podem atrapalhar a movimentação dos dentes.'),
        ],
        'quadro': ('SE ALGUMA PEÇA SOLTAR OU QUEBRAR', [
            '<b>Bráquete solto:</b> ele pode continuar preso ao fio. Não tente colá-lo nem retirá-lo. Se a peça '
            'sair, guarde-a e entre em contato para agendar o reparo.',
            '<b>Fio solto ou espetando:</b> cubra a ponta com a cera ortodôntica e entre em contato. Não corte o '
            'fio em casa.',
            '<b>Manutenções e contenção:</b> faltas atrasam o tratamento. Ao final, você receberá uma '
            'contenção, que mantém os dentes na nova posição.',
        ]),
        'contato': ('ENTRE EM CONTATO SE APRESENTAR:',
                    ['DOR FORTE QUE NÃO MELHORA;', 'FERIDA QUE NÃO MELHORA, MESMO COM O USO DA CERA;',
                     'BRÁQUETE, ANEL OU FIO SOLTO OU QUEBRADO;'],
                    ['FIO ESPETANDO A BOCHECHA, A LÍNGUA OU A GENGIVA;',
                     'GENGIVA INCHADA OU SANGRANDO, MESMO COM A ESCOVAÇÃO;', 'QUALQUER ALTERAÇÃO QUE CAUSE DÚVIDA.'],
                    'PANCADA NA BOCA COM DENTE AMOLECIDO OU APARELHO DESLOCADO: ENTRE EM CONTATO IMEDIATAMENTE.'),
        'fim': ('Um sorriso em construção!',
                'Cada consulta é um passo em direção ao resultado. Com a sua colaboração, o tratamento tende a '
                'ser <nv>mais rápido e eficiente</nv>. Estou à disposição para qualquer dúvida.'),
    }),
    'rem': ('orientacoes_aparelho_removivel', {
        'titulo_pdf': 'Cuidados com o aparelho removível',
        'chamada': 'ORTODONTIA  |  GUIA DO PACIENTE',
        'titulo': ['Cuidados com o', 'aparelho removível'],
        'subtitulo': 'Aparelhos ortopédicos e contenções removíveis',
        'intro': 'O aparelho removível só trabalha <b>enquanto está na boca</b>. O resultado depende do uso '
                 'correto e dos cuidados abaixo. Em caso de dúvida, fale com a cirurgiã-dentista.',
        'pag1': [
            ('Use pelo tempo indicado.',
             'Use o aparelho pelo número de horas por dia indicado pela cirurgiã-dentista, <b>inclusive para '
             'dormir, quando assim for orientado</b>. Quanto mais regular o uso, melhor o resultado. O tempo '
             'indicado está anotado na página 2.'),
            ('Retire para comer.',
             'Retire o aparelho <b>antes das refeições</b> e guarde-o na caixinha. Depois de comer, escove os '
             'dentes antes de recolocá-lo, para não prender restos de alimento entre o aparelho e os dentes.'),
            ('Limpe o aparelho todos os dias.',
             'Escove o aparelho por dentro e por fora com escova macia e <b>sabão neutro</b> e enxágue em água '
             'corrente fria. <b>Não use água quente</b>, álcool nem água sanitária: eles deformam ou danificam '
             'o aparelho.'),
            ('Guarde sempre na caixinha.',
             'Fora da boca, o aparelho deve ficar na caixinha. <b>Nunca o embrulhe em guardanapo ou papel</b>: '
             'é comum ser jogado fora por engano. Mantenha-o longe do calor, do sol e de animais de estimação, '
             'que costumam mordê-lo.'),
            ('Coloque e retire com cuidado.',
             'Encaixe e retire o aparelho com os dedos, sem morder para encaixar e sem forçar os grampos. '
             '<b>Não brinque com o aparelho</b> usando a língua e evite deixá-lo cair: quedas e manipulação '
             'quebram ou soltam as peças.'),
        ],
        'pag2': [
            ('Não faça ajustes em casa.',
             'Não dobre os grampos nem corte ou lixe o aparelho. <b>Se machucar, apertar demais ou não '
             'encaixar</b>, entre em contato com a cirurgiã-dentista. Leve o aparelho a todas as consultas.'),
            ('Parafuso expansor (se houver).',
             'Se o seu aparelho tem parafuso, ative-o <b>somente da forma e com a frequência indicadas</b> pela '
             'cirurgiã-dentista, com a chave entregue no consultório. Não faça ativações extras.'),
        ],
        'quadro': ('NOS PRIMEIROS DIAS', [
            '<b>Fala e saliva:</b> é normal falar um pouco diferente e produzir mais saliva no início. Isso '
            'melhora com o uso contínuo; ler em voz alta ajuda na adaptação.',
            '<b>Pressão nos dentes:</b> uma leve pressão é esperada no início e após os ajustes. Se precisar de '
            'medicação, use somente a indicada pela cirurgiã-dentista.',
            '<b>Contenção removível:</b> ela mantém os dentes na posição conquistada. Sem o uso correto, os '
            'dentes podem voltar a se mover.',
        ]),
        'extras': ['TEMPO DE USO POR DIA:'],
        'contato': ('ENTRE EM CONTATO SE:',
                    ['O APARELHO QUEBRAR, TRINCAR OU PERDER ALGUMA PEÇA;', 'O APARELHO NÃO ENCAIXAR OU FICAR FROUXO;',
                     'O APARELHO FOR PERDIDO;'],
                    ['DOR, FERIDA OU MACHUCADO CAUSADO PELO APARELHO;',
                     'VERMELHIDÃO OU INCHAÇO NA GENGIVA OU NO CÉU DA BOCA;', 'QUALQUER DÚVIDA SOBRE O USO.'],
                    'NÃO TENTE CONSERTAR O APARELHO EM CASA: LEVE-O AO CONSULTÓRIO.'),
        'fim': ('O resultado depende do uso!',
                'Usado corretamente, o aparelho faz o seu trabalho de forma <nv>mais rápida e eficiente</nv>. '
                'Conte comigo em cada etapa. Estou à disposição para qualquer dúvida.'),
    }),
    'cas': ('orientacoes_clareamento_caseiro', {
        'titulo_pdf': 'Clareamento caseiro supervisionado',
        'chamada': 'CLAREAMENTO  |  GUIA DO PACIENTE',
        'titulo': ['Clareamento caseiro', 'supervisionado'],
        'subtitulo': 'Uso da moldeira em casa, com acompanhamento profissional',
        'intro': 'O clareamento caseiro é feito em casa, com moldeira e gel clareador, <b>sempre com o '
                 'acompanhamento da cirurgiã-dentista</b>. Siga as orientações abaixo e, em caso de dúvida, '
                 'fale com ela antes de continuar.',
        'pag1': [
            ('Antes de colocar a moldeira.',
             'Escove os dentes com escova macia e o creme dental indicado e passe o fio dental. <b>Os dentes '
             'devem estar limpos</b> para que o gel atue de forma uniforme.'),
            ('Aplique o gel na quantidade certa.',
             'Coloque o gel no centro da marca de cada dente na moldeira, <b>somente na quantidade ensinada na '
             'consulta</b>. Encaixe a moldeira e retire, com o dedo ou com uma escova seca, o gel que escorrer '
             'para a gengiva.'),
            ('Respeite o tempo de uso.',
             'Use a moldeira <b>somente pelo tempo indicado pela cirurgiã-dentista</b>, anotado na página 2. '
             '<b>Nunca durma com a moldeira:</b> o tempo de uso seria ultrapassado, causando sensibilidade.'),
            ('Depois de retirar a moldeira.',
             'Enxágue a boca com água e <b>aguarde pelo menos 30 minutos</b> para comer, beber ou escovar os '
             'dentes. Lave a moldeira com água fria, deixe secar com a caixinha aberta e guarde-a.'),
            ('Cuide da moldeira.',
             'Não use água quente, álcool nem produtos de limpeza na moldeira: <b>eles podem deformá-la</b>. '
             'Guarde-a sempre na caixinha, longe do calor e do sol.'),
            ('Alimentação durante o tratamento.',
             'Não é preciso fazer dieta, mas <b>reduza alimentos e bebidas ácidos</b> (limão, laranja, '
             'refrigerantes), que aumentam a sensibilidade. Evite café, chá-preto, vinho, açaí e refrigerante '
             'de cola por pelo menos 1 hora após o uso do gel.'),
        ],
        'pag2': [
            ('Sensibilidade.',
             'Uma sensibilidade leve é comum durante o clareamento. <b>Se for forte ou não passar, interrompa o '
             'uso e entre em contato.</b> Use somente a medicação e o creme dental indicados pela '
             'cirurgiã-dentista.'),
        ],
        'quadro': ('PARA UM BOM RESULTADO', [
            '<b>Não use outros clareadores</b> (cremes dentais, pós, fitas ou receitas caseiras) durante o '
            'tratamento.',
            '<b>Não interrompa o tratamento</b> sem orientação e compareça às consultas: faltas e interrupções '
            'prejudicam o resultado.',
            '<b>Restaurações, facetas e coroas não clareiam.</b> Se for preciso trocá-las para acompanhar a nova '
            'cor, isso será avaliado ao final.',
            '<b>Depois do tratamento:</b> o excesso de café, vinho, refrigerante e cigarro faz a cor escurecer mais '
            'cedo, mas os dentes continuam mais claros do que antes.',
        ]),
        'extras': ['GEL CLAREADOR:', 'TEMPO DE USO POR DIA:'],
        'contato': ('INTERROMPA O USO E ENTRE EM CONTATO SE:',
                    ['SENSIBILIDADE FORTE OU QUE NÃO PASSA;', 'ARDÊNCIA, FERIDA OU IRRITAÇÃO NA GENGIVA;'],
                    ['MANCHAS ESBRANQUIÇADAS NA GENGIVA, NA LÍNGUA OU NA BOCHECHA;',
                     'MOLDEIRA MACHUCANDO, QUEBRADA OU SEM ENCAIXE.'],
                    'MANCHAS BRANCAS NA GENGIVA INDICAM EXCESSO DE GEL: PARE O USO E ENTRE EM CONTATO.'),
        'fim': ('Um sorriso mais claro, com segurança!',
                'Seguindo estas orientações, o clareamento tende a ser <nv>mais confortável e eficiente</nv>. '
                'Estou à disposição para qualquer dúvida.'),
    }),
}


if __name__ == '__main__':
    fm = {}
    for chave, (arq, d) in ORIENTACOES.items():
        doc = Doc(arq, d)
        fm[chave] = doc.gerar()
        print('docs/%s.pdf  (sobra: pág. 1 %.0f pt, pág. 2 %.0f pt)' % (arq, *doc.sobra))
    print('\nMapa para o index.html (dentro de FM.o):')
    for k, v in fm.items():
        print('"%s":%s' % (k, json.dumps(v, separators=(',', ':'))))
