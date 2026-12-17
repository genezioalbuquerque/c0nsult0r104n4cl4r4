"""Gera a identidade visual da Dra. Ana Clara Batista (imagens da raiz do repositório).

Uso:  python3 fonte/gerar_identidade.py [--foto CAMINHO.jpg]
Saída: logo.png, logo-branca.png, logo-horizontal.png, marmore.jpg, marca-dagua.png, monograma.png, foto.png
       e fonte/saida/ (logo, foto e papel no formato das imagens dos PDFs de docs/)
Sem --foto, mantém o foto.png atual.

A logo vem da logo original da Dra. (PNG preto), vetorizada com potrace:
  fonte/logo-vetor.svg     contorno vetorial (para usos futuros)
  fonte/logo-mascara.png   a mesma logo renderizada em alta resolução (tinta = branco), base deste script
O monograma "AC" do papel Padrão usa as letras A e C da própria logo.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

# Paleta escolhida: opção A, "Ouro e bronze" (cores da Dra.: #A47B25 · #D4AF37 · #C9B037 · #BC9C57 · #F3F3F3)
BRONZE = (164, 123, 37)    # #A47B25  títulos, barras
OURO_D = (212, 175, 55)    # #D4AF37  destaques, filetes
OLIVA = (201, 176, 55)     # #C9B037
CHAMPANHE = (188, 156, 87)  # #BC9C57
OURO = [OURO_D, BRONZE, OLIVA, (176, 136, 48), OURO_D]  # gradiente metálico da logo
VEIO1, VEIO2 = OURO_D, BRONZE                            # veios do mármore
MARCA = OURO_D                                           # marca d'água e monograma

# ---------- partes da logo (coordenadas na máscara de 6377 x 1325 px) ----------
MASC = Image.open(os.path.join(AQUI, 'logo-mascara.png')).convert('L')


def parte(caixa):
    m = MASC.crop(caixa)
    return m.crop(m.getbbox())


SIMBOLO = parte((0, 0, 950, MASC.height))          # arco com o "a" e o "C" e o ponto
NOME = parte((1200, 230, MASC.width, 760))         # "Dra. Ana Clara Batista"
SUB = parte((1200, 880, MASC.width, MASC.height))  # "CIRURGIÃ - DENTISTA"
LETRA_A = parte((2240, 250, 2560, 700))
LETRA_C = parte((3320, 250, 3690, 700))


def suave(cor, delta):
    """Opacidade para a cor clarear o branco no máximo `delta` níveis (mesma suavidade em qualquer tom)."""
    return delta / max(255 - v for v in cor)


def esc(m, k):
    return m.resize((max(1, round(m.width * k)), max(1, round(m.height * k))), Image.LANCZOS)


def gradiente(w, h, cores):
    """Gradiente metálico diagonal."""
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(0, 1, h)[:, None]
    t = x * .65 + y * .35
    pos = np.linspace(0, 1, len(cores))
    out = np.zeros((h, w, 3))
    for c in range(3):
        out[..., c] = np.interp(t, pos, [k[c] for k in cores])
    return Image.fromarray(out.astype('uint8'), 'RGB')


def pinta(mask, cor):
    """Máscara L -> RGBA com cor sólida ou o gradiente dourado ('ouro')."""
    rgb = gradiente(mask.width, mask.height, OURO) if cor == 'ouro' else Image.new('RGB', mask.size, cor)
    rgb.putalpha(mask)
    return rgb


def logo_empilhada(cor='ouro'):
    """Símbolo em cima, nome e profissão embaixo (como no papel timbrado antigo)."""
    s, sub = esc(SIMBOLO, .72), esc(SUB, .92)
    W = max(NOME.width, sub.width)
    g1, g2 = 70, 110
    H = s.height + g1 + NOME.height + g2 + sub.height
    m = Image.new('L', (W, H), 0)
    m.paste(s, ((W - s.width) // 2, 0))
    m.paste(NOME, ((W - NOME.width) // 2, s.height + g1))
    m.paste(sub, ((W - sub.width) // 2, s.height + g1 + NOME.height + g2))
    return pinta(m, cor)


def logo_horizontal(cor='ouro'):
    """Layout original: símbolo à esquerda, nome e profissão à direita."""
    return pinta(MASC.crop(MASC.getbbox()), cor)


def com_margem(im, mx, my):
    out = Image.new('RGBA', (im.width + 2 * mx, im.height + 2 * my), (0, 0, 0, 0))
    out.paste(im, (mx, my), im)
    return out


def salva_png(im, nome, larg=None):
    if larg and im.width != larg:
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    p = os.path.join(RAIZ, nome)
    im.save(p, optimize=True)
    print(nome, im.size, os.path.getsize(p) // 1024, 'KB')
    return im


def monograma():
    """"AC" com as letras da logo, bem claro, no meio da página do papel Padrão."""
    a, c = esc(LETRA_A, 1.5), esc(LETRA_C, 1.5)
    sobre = int(a.width * .16)  # as letras se tocam de leve, como num monograma
    W, H = a.width + c.width - sobre, max(a.height, c.height)
    m = np.zeros((H, W), np.uint8)
    m[H - a.height:, :a.width] = np.asarray(a)
    y0, x0 = (H - c.height) // 2, a.width - sobre
    m[y0:y0 + c.height, x0:x0 + c.width] = np.maximum(m[y0:y0 + c.height, x0:x0 + c.width], np.asarray(c))
    im = Image.new('RGBA', (W, H), MARCA + (0,))
    k = suave(MARCA, 17)  # bem claro (no máximo 17 níveis abaixo do branco)
    im.putalpha(Image.fromarray(m).point(lambda v: int(v * k)))
    return im


def marca_dagua(lado=1400):
    """Símbolo da logo, grande e bem claro, no centro da página."""
    m = esc(SIMBOLO, lado / max(SIMBOLO.size))
    rgb = Image.new('RGB', m.size, MARCA)
    k = suave(MARCA, 18)
    rgb.putalpha(m.point(lambda v: int(v * k)))
    return rgb


def marmore(w=1240, h=1754):
    """Veios de fonte/marmore-base.jpg recoloridos em ouro e bronze, bem suaves, sobre fundo branco."""
    g = Image.open(os.path.join(AQUI, 'marmore-base.jpg')).convert('L').resize((w, h), Image.LANCZOS)
    L = np.asarray(g).astype(float)
    fundo, escuro = np.percentile(L, 60), np.percentile(L, 0.3)
    d = np.clip((fundo - L) / (fundo - escuro), 0, 1)[..., None]
    pap, v1, v2 = (np.array(c, float) for c in ((255, 255, 255), VEIO1, VEIO2))
    a = np.clip(d * 1.5, 0, 1)            # veios claros: ouro
    b = np.clip((d - .55) / .45, 0, 1)    # miolo dos veios: bronze
    k1, k2 = suave(VEIO1, 10), suave(VEIO2, 5)
    cor = pap * (1 - a * k1) + v1 * a * k1
    cor = cor * (1 - b * k2) + v2 * b * k2
    cor += np.random.default_rng(5).normal(0, .6, (h, w, 1))
    return Image.fromarray(np.clip(cor, 0, 255).astype('uint8'))


def foto_circular(arq, lado=560, cx=.522, cy=.255, frac=.52):
    """Foto profissional em círculo, com aro dourado (centro do rosto em cx, cy; frac = largura do recorte)."""
    im = Image.open(arq).convert('RGB')
    L = int(im.width * frac); x0 = int(im.width * cx - L / 2); y0 = int(im.height * cy - L * .42)
    im = im.crop((x0, y0, x0 + L, y0 + L)).resize((lado, lado), Image.LANCZOS)
    S = 4
    b = int(lado * .035) * S
    m = Image.new('L', (lado * S, lado * S), 0); ImageDraw.Draw(m).ellipse((b, b, lado * S - b, lado * S - b), fill=255)
    m = m.resize((lado, lado), Image.LANCZOS)
    aro = Image.new('L', (lado * S, lado * S), 0); ImageDraw.Draw(aro).ellipse((0, 0, lado * S - 1, lado * S - 1), fill=255)
    aro = aro.resize((lado, lado), Image.LANCZOS)
    out = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    out.paste(pinta(aro, 'ouro'), (0, 0))
    im.putalpha(m); out.paste(im, (0, 0), im)
    return out


def no_quadro(im, W, H, margem=8, alinha='centro'):
    """Encaixa a imagem num quadro W x H transparente (formato das imagens dos PDFs de docs/)."""
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    k = min((W - 2 * margem) / im.width, (H - 2 * margem) / im.height)
    r = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x = margem if alinha == 'esquerda' else (W - r.width) // 2
    cv.paste(r, (x, (H - r.height) // 2), r)
    return cv


if __name__ == '__main__':
    salva_png(com_margem(logo_empilhada(), 40, 40), 'logo.png', 1400)
    salva_png(com_margem(logo_horizontal((255, 255, 255)), 30, 30), 'logo-branca.png', 1400)
    salva_png(com_margem(logo_horizontal(), 30, 30), 'logo-horizontal.png', 1600)
    p = marmore()
    p.save(os.path.join(RAIZ, 'marmore.jpg'), quality=86, optimize=True, progressive=True)
    print('marmore.jpg', p.size, os.path.getsize(os.path.join(RAIZ, 'marmore.jpg')) // 1024, 'KB')
    salva_png(marca_dagua(), 'marca-dagua.png')
    salva_png(monograma(), 'monograma.png')
    if '--foto' in sys.argv:
        salva_png(foto_circular(sys.argv[sys.argv.index('--foto') + 1]), 'foto.png')
    # imagens no formato dos PDFs de docs/ (usadas por fonte/refazer_docs.py)
    sd = os.path.join(AQUI, 'saida')
    os.makedirs(sd, exist_ok=True)
    f = Image.open(os.path.join(RAIZ, 'foto.png')).convert('RGBA').resize((600, 600), Image.LANCZOS)
    cv = Image.new('RGBA', (800, 859), (0, 0, 0, 0)); cv.paste(f, (100, 859 - 600 - 30), f)
    cv.save(os.path.join(sd, 'foto-docs.png'))
    no_quadro(logo_horizontal((255, 255, 255)), 1150, 379, alinha='esquerda').save(os.path.join(sd, 'logo-docs.png'))
    no_quadro(logo_horizontal(), 1800, 578).save(os.path.join(sd, 'logo-docs-cor.png'))
    # papel liso (sem veios) para os PDFs de docs/ que tinham fundo de mármore
    arr = np.clip(np.full((1754, 1240, 3), (252, 250, 245), float) + np.random.default_rng(3).normal(0, 1.4, (1754, 1240, 1)), 0, 255)
    Image.fromarray(arr.astype('uint8')).save(os.path.join(sd, 'papel-liso.jpg'), quality=86)
    print('ok')
