"""Cartões animados de demonstração para os Shorts 2D (tipo "custom" da fabrica.py).

Cada função recebe (video, t, prog) e devolve a imagem do cartão naquele instante. No montagem.py do vídeo:
    import cartoes_demo as demo
    produzir(__file__, {"poe": demo.poe})
e no roteiro: {"tipo": "custom", "nome": "poe", "y": 430}.
Tudo é ilustração: nada aqui é medição nem tela real de um produto.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from fabrica import CORES, ajustar, icone
from video import fonte, pop, suave

S = 2  # desenha em 2x e reduz (bordas suaves)
ESCURO, CLARO, CINZA = (24, 30, 38), (255, 255, 255), (120, 128, 138)
VERDE, VERM, AMAR, AZUL, AZULE = CORES["verde"], CORES["vermelho"], CORES["amarelo"], CORES["azul"], CORES["azul_escuro"]


def mix(a, b, p):
    p = min(max(p, 0.0), 1.0)
    return tuple(round(x + (y - x) * p) for x, y in zip(a, b))


class Cartao:
    """Cartão com sombra e barra de título; coordenadas em 1x a partir do canto do cartão."""

    def __init__(self, w, h, titulo=None, cor=AZULE, fundo=CLARO):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", ((w + 40) * S, (h + 46) * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rr(4, 12, w + 4, h + 12, 38, (0, 0, 0, 70))
        self.rr(0, 0, w, h, 38, fundo)
        if titulo:
            self.rr(0, 0, w, 92, 38, cor)
            self.ret(0, 54, w, 92, cor)
            self.txt(w / 2, 47, titulo, 48, CLARO, larg=w - 60)

    def p(self, v):
        return (v + 20) * S

    def ret(self, x0, y0, x1, y1, cor):
        self.d.rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), fill=cor)

    def rr(self, x0, y0, x1, y1, r, cor=None, borda=None, w=6):
        self.d.rounded_rectangle((self.p(x0), self.p(y0), self.p(x1), self.p(y1)), r * S, fill=cor, outline=borda,
                                 width=w * S if borda else 0)

    def circ(self, cx, cy, r, cor=None, borda=None, w=6):
        if r > 0:
            self.d.ellipse((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), fill=cor, outline=borda,
                           width=w * S if borda else 0)

    def lin(self, pts, cor, w=8):
        self.d.line([(self.p(x), self.p(y)) for x, y in pts], fill=cor, width=round(w * S), joint="curve")
        r = w * S / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((self.p(x) - r, self.p(y) - r, self.p(x) + r, self.p(y) + r), fill=cor)

    def pol(self, pts, cor):
        self.d.polygon([(self.p(x), self.p(y)) for x, y in pts], fill=cor)

    def arco(self, cx, cy, r, a0, a1, cor, w=10):
        self.d.arc((self.p(cx - r), self.p(cy - r), self.p(cx + r), self.p(cy + r)), a0, a1, fill=cor, width=round(w * S))

    def txt(self, x, y, s, tam, cor=(25, 25, 25), peso="black", anchor="mm", larg=None):
        f = ajustar(s, tam * S, larg * S, peso) if larg else fonte(round(tam * S), peso)
        self.d.text((self.p(x), self.p(y)), s, font=f, fill=cor, anchor=anchor)

    def ico(self, tipo, x, y, r):
        icone(self.d, tipo, self.p(x), self.p(y), r * S)

    def fim(self):
        return self.im.reduce(S)


# ------------------------------------------------------------------ desenhos pequenos
def _camera(c, x, y, k=1.0, cor=(238, 242, 246), led=None):
    c.rr(x - 62 * k, y - 28 * k, x + 34 * k, y + 28 * k, 14 * k, cor, ESCURO, 5)
    c.rr(x + 30 * k, y - 34 * k, x + 58 * k, y + 34 * k, 10 * k, ESCURO)
    c.circ(x + 46 * k, y, 11 * k, (90, 140, 200))
    c.lin([(x - 22 * k, y + 28 * k), (x - 22 * k, y + 58 * k)], ESCURO, 9 * k)
    c.lin([(x - 52 * k, y + 60 * k), (x + 8 * k, y + 60 * k)], ESCURO, 9 * k)
    if led:
        c.circ(x - 44 * k, y - 10 * k, 7 * k, led)


def _gravador(c, x, y, k=1.0, led=VERDE):
    c.rr(x - 120 * k, y - 36 * k, x + 120 * k, y + 36 * k, 12 * k, ESCURO)
    c.circ(x - 90 * k, y, 9 * k, led)
    c.circ(x - 62 * k, y, 9 * k, (80, 90, 100))
    for i in range(6):
        c.lin([(x + (10 + i * 16) * k, y - 16 * k), (x + (10 + i * 16) * k, y + 16 * k)], (80, 90, 100), 5 * k)
    for s in (-80, 80):
        c.lin([(x + s * k, y + 38 * k), (x + s * k, y + 46 * k)], ESCURO, 14 * k)


def _roteador(c, x, y, k=1.0, cor=ESCURO, led=VERDE):
    c.lin([(x - 60 * k, y - 20 * k), (x - 74 * k, y - 84 * k)], cor, 11 * k)
    c.lin([(x + 60 * k, y - 20 * k), (x + 74 * k, y - 84 * k)], cor, 11 * k)
    c.rr(x - 100 * k, y - 26 * k, x + 100 * k, y + 28 * k, 16 * k, cor)
    for i in range(4):
        c.circ(x + (-48 + i * 32) * k, y + 2 * k, 7 * k, led)


def _ondas(c, x, y, t, cor, n=3, r0=40, passo=36, a0=-50, a1=50, w=10):
    fase = (t * 1.6) % 1
    for i in range(n):
        f = ((i + fase) % n) / n
        c.arco(x, y, r0 + f * n * passo, a0, a1, mix(cor, CLARO, f * 0.75), w)


def _controle(c, x, y, k=1.0, apertado=False, cor=ESCURO):
    c.rr(x - 44 * k, y - 78 * k, x + 44 * k, y + 78 * k, 28 * k, cor)
    c.circ(x, y - 28 * k, (20 if apertado else 24) * k, VERM if apertado else (200, 60, 50))
    c.circ(x, y + 32 * k, 20 * k, (90, 100, 112))


# ------------------------------------------------------------------ 50: bipe do gravador
def bipe(v, t, prog):
    c = Cartao(940, 480, "O GRAVADOR ESTÁ AVISANDO", VERM)
    bate = (t * 2.5) % 1 < 0.5
    _gravador(c, 470, 330, 1.7, VERM if bate else (90, 40, 40))
    for s in (-1, 1):
        for i in range(3):
            f = ((t * 2.5) % 1 + i) / 3
            r = 250 + f * 150
            a = (-17, 17) if s > 0 else (163, 197)
            c.arco(470, 330, r, a[0], a[1], mix(VERM, CLARO, f), 14)
    if bate:
        c.txt(470, 178, "BIP!  BIP!  BIP!", 76, VERM)
    return c.fim()


# ------------------------------------------------------------------ 51: lanterna achando a lente
def lanterna(v, t, prog):
    w, h = 960, 540
    c = Cartao(w, h, "TESTE DA LANTERNA", AZULE, (14, 18, 26))
    # quarto escuro: criado-mudo, relógio, quadro e tomada
    c.rr(90, 400, 870, 416, 6, (40, 48, 62))
    c.rr(560, 250, 760, 398, 20, (58, 66, 82))          # relógio
    c.rr(580, 272, 740, 340, 10, (20, 24, 32))
    c.txt(660, 307, "22:41", 46, (120, 40, 40))
    c.rr(170, 170, 330, 300, 8, (48, 54, 68), (74, 66, 50), 8)   # quadro
    c.rr(400, 300, 460, 372, 10, (66, 72, 86))          # tomada
    # facho que varre e para no relógio
    k = suave(prog / 0.62)
    alvo = 180 + (660 - 180) * k
    ox, oy = 250, h - 20
    ay = 300 + 66 * k
    camada = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(camada)
    for rr, al in ((150, 34), (112, 44), (76, 60)):
        dd.ellipse((c.p(alvo - rr), c.p(ay - rr), c.p(alvo + rr), c.p(ay + rr)), fill=(255, 240, 190, al))
    dist = math.hypot(alvo - ox, ay - oy) or 1
    nx, ny = -(ay - oy) / dist * 140, (alvo - ox) / dist * 140   # abre o facho na perpendicular
    dd.polygon([(c.p(ox), c.p(oy)), (c.p(alvo + nx), c.p(ay + ny)), (c.p(alvo - nx), c.p(ay - ny))], fill=(255, 240, 190, 30))
    recorte = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(recorte).rounded_rectangle((c.p(0), c.p(94), c.p(w), c.p(h)), 38 * S, fill=255)
    vazio = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    c.im.alpha_composite(Image.composite(camada, vazio, recorte))
    c.d = ImageDraw.Draw(c.im)
    c.rr(ox - 34, h - 74, ox + 34, h - 14, 12, (210, 216, 224))   # celular
    # brilho da lente
    b = suave((prog - 0.58) / 0.12)
    c.circ(660, 372, 9, mix((30, 34, 44), (120, 200, 255), b))
    if b > 0:
        p = 0.75 + 0.25 * math.sin(t * 9)
        for a in range(0, 360, 45):
            r = (46 if a % 90 == 0 else 26) * b * p
            c.lin([(660, 372), (660 + r * math.cos(math.radians(a)), 372 + r * math.sin(math.radians(a)))], (200, 235, 255), 4)
        c.circ(660, 372, 11 * b, CLARO)
        c.circ(660, 372, 62 * b, None, VERM, 7)
        c.txt(660, 478, "A LENTE BRILHA!", 44 * min(1, pop(b)) + 1, AMAR)
    return c.fim()


# ------------------------------------------------------------------ 52: faixa rolando no monitor e loop de terra
def tela_faixa(v, t, prog):
    w, h = 960, 560
    c = Cartao(w, h, None, fundo=(18, 22, 28))
    x0, y0, x1, y1 = 26, 26, w - 26, h - 26
    c.ret(x0, y0, x1, y1, (134, 176, 206))
    c.ret(x0, 330, x1, y1, (150, 146, 138))
    c.pol([(120, 330), (120, 200), (270, 120), (420, 200), (420, 330)], (222, 204, 170))
    c.ret(235, 235, 305, 330, (120, 84, 60))
    c.ret(520, 190, 850, 330, (96, 104, 112))
    for x in range(540, 850, 34):
        c.lin([(x, 200), (x, 326)], (70, 78, 86), 7)
    c.rr(470, 380, 700, 450, 26, (196, 70, 60))
    c.circ(520, 452, 24, ESCURO)
    c.circ(650, 452, 24, ESCURO)
    # faixas subindo
    camada = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(camada)
    alt = y1 - y0
    for j in range(2):
        yc = y1 - ((t * 150 + j * alt * 0.62) % (alt + 150)) + 75
        for i in range(14):
            q = i / 13
            al = round(165 * math.sin(math.pi * q))
            ya, yb = yc - 75 + i * 10.7, yc - 75 + (i + 1) * 10.7
            ya, yb = max(ya, y0), min(yb, y1)
            if yb > ya:
                dd.rectangle((c.p(x0), c.p(ya), c.p(x1), c.p(yb)), fill=(255, 255, 255, al))
    c.im.alpha_composite(camada)
    c.d = ImageDraw.Draw(c.im)
    c.circ(66, 68, 12, VERM if int(t * 2) % 2 else (120, 30, 30))
    c.txt(90, 68, "CAM 3", 36, CLARO, anchor="lm")
    c.pol([(w - 82, 250), (w - 46, 250), (w - 64, 214)], VERM)
    c.lin([(w - 64, 250), (w - 64, 330)], VERM, 12)
    return c.fim()


def loop_terra(v, t, prog):
    w, h = 980, 520
    c = Cartao(w, h, "LOOP DE TERRA", VERM)
    a = suave(prog / 0.2)
    _camera(c, 200, 190, 1.35)
    _gravador(c, 770, 196, 1.05)
    c.txt(200, 316 - 8, "CÂMERA", 30, CINZA)
    c.txt(770, 272, "GRAVADOR", 30, CINZA)
    c.lin([(285, 190), (640, 190)], (70, 78, 90), 12)
    c.txt(462, 160, "cabo de vídeo", 30, CINZA, "bold")
    for x, y0 in ((110, 262), (770, 300)):
        c.lin([(x, y0), (x, 392)], VERDE, 9)
        for i, ww in enumerate((54, 36, 18)):
            c.lin([(x - ww, 398 + i * 15), (x + ww, 398 + i * 15)], VERDE, 8)
    c.txt(110, 462, "terra 1", 32, VERDE, "bold")
    c.txt(770, 462, "terra 2", 32, VERDE, "bold")
    if a > 0:
        # corrente circulando pelo cabo
        for i in range(6):
            f = ((t * 0.55) + i / 6) % 1
            c.circ(296 + f * 336, 190, 11 * a, VERM)
        ent = suave((prog - 0.35) / 0.2)
        if ent > 0:
            c.txt(440, 372, "2 terras diferentes", 40 * ent + 1, VERM)
            c.txt(440, 424, "= faixa na imagem", 40 * ent + 1, VERM)
    return c.fim()


# ------------------------------------------------------------------ 54: rede antiga x rede nova
def _rede(v, t, prog, igual: bool):
    w, h = 980, 540
    c = Cartao(w, h, "MESMO NOME, MESMA SENHA" if igual else "A CÂMERA PROCURA A REDE ANTIGA", VERDE if igual else VERM)
    _camera(c, 190, 250, 1.4, led=VERDE if igual and prog > 0.4 else VERM)
    c.rr(50, 372, 350, 470, 20, (238, 242, 246))
    c.txt(200, 398, "Rede salva:", 28, CINZA, "bold")
    c.txt(200, 440, "CASA_ANTONIO", 34, larg=280)
    ok = igual and prog > 0.4
    _ondas(c, 262, 250, t, VERDE if ok else AMAR, 4, 40, 44, -28, 28, 11)
    _roteador(c, 770, 250, 1.3, led=VERDE)
    nome = "CASA_ANTONIO" if igual else "FIBRA_5521"
    k = pop((prog - 0.08) / 0.18)
    c.rr(610, 372, 930, 470, 20, mix((238, 242, 246), (220, 246, 230) if igual else (252, 226, 222), min(k, 1)))
    c.txt(770, 398, "Roteador novo:", 28, CINZA, "bold")
    c.txt(770, 440, nome, 34, VERDE if igual else VERM, larg=300)
    if not igual:
        c.txt(520, 250, "?", 110 + 10 * math.sin(t * 5), VERM)
    elif ok:
        c.ico("ok", 520, 250, 52 * min(1.0, pop((prog - 0.4) / 0.15)))
    return c.fim()


def rede_antiga(v, t, prog):
    return _rede(v, t, prog, False)


def rede_igual(v, t, prog):
    return _rede(v, t, prog, True)


# ------------------------------------------------------------------ 55: código fixo x rolante
def _codigos(t, prog, rolante: bool):
    w, h = 960, 560
    c = Cartao(w, h, "CÓDIGO ROLANTE: MUDA SEMPRE" if rolante else "CÓDIGO FIXO: SEMPRE IGUAL", VERDE if rolante else VERM)
    codigos = ("7K2-91", "Q4M-38", "B9X-05") if rolante else ("A7F-3C",) * 3
    n = min(3, int(prog / 0.17) + 1)
    batendo = prog < 0.51 and (prog / 0.17) % 1 < 0.35
    _controle(c, 130, 250, 1.35, batendo)
    if batendo:
        _ondas(c, 180, 220, t, AMAR, 3, 30, 26, -40, 40, 9)
    for i in range(3):
        y = 160 + i * 78
        c.txt(300, y, f"{i + 1}º aperto", 34, CINZA, "bold", "lm")
        if i < n:
            s = min(1.0, pop((prog - i * 0.17) / 0.09))
            c.rr(500, y - 32, 500 + 390 * s, y + 32, 18, (232, 246, 237) if rolante else (252, 230, 226))
            if s > 0.8:
                c.txt(695, y, codigos[i], 46, VERDE if rolante else VERM)
    k = suave((prog - 0.6) / 0.12)
    if k > 0:
        c.rr(40, 400, w - 40, 520, 24, ESCURO)
        c.txt(74, 460, f"Copiado: {codigos[0]}", 40, CLARO, "bold", "lm")
        if prog > 0.74:
            s = min(1.0, pop((prog - 0.74) / 0.1))
            c.ico("x" if rolante else "!", 560, 460, 36 * s)
            c.txt(612, 460, "NÃO ABRE" if rolante else "ABRE!", 46, (120, 230, 160) if rolante else (255, 140, 120), anchor="lm")
    return c.fim()


def codigo_fixo(v, t, prog):
    return _codigos(t, prog, False)


def codigo_rolante(v, t, prog):
    return _codigos(t, prog, True)


# ------------------------------------------------------------------ 56: potência do switch PoE
def poe(v, t, prog):
    w, h = 980, 540
    n = min(8, int(prog / 0.085) + 1)
    estourou = n >= 8 and prog > 0.7
    c = Cartao(w, h, "POTÊNCIA TOTAL DO SWITCH", VERM if estourou else AZULE)
    c.rr(50, 130, w - 50, 270, 22, ESCURO)
    for i in range(8):
        x = 104 + i * 110
        viva = i < n and not (estourou and i < 8 and (int(t * 5) + i) % 3 != 0)
        c.rr(x - 38, 158, x + 38, 226, 8, (60, 70, 82))
        c.rr(x - 24, 176, x + 24, 226, 4, (24, 30, 38))
        c.circ(x, 248, 9, VERDE if viva else ((150, 40, 40) if estourou else (70, 80, 92)))
        if i < n:
            c.lin([(x, 226), (x, 300)], AMAR if viva else (150, 156, 164), 9)
    # barra de energia
    bx0, bx1, by = 60, w - 60, 390
    lim = bx0 + (bx1 - bx0) * 0.80
    c.rr(bx0, by - 36, bx1, by + 36, 36, (226, 231, 237))
    cheio = min(1.0, n / 8 * 0.93 + 0.012 * math.sin(t * 7))
    c.rr(bx0, by - 36, bx0 + max(72, (bx1 - bx0) * cheio), by + 36, 36, VERM if n >= 7 else AMAR if n >= 6 else VERDE)
    c.lin([(lim, by - 58), (lim, by + 58)], ESCURO, 8)
    c.txt(lim, by - 78, "LIMITE", 32, ESCURO)
    if estourou:
        c.txt(w / 2, 492, "PASSOU DO LIMITE: COMEÇA A CAIR", 42, VERM, larg=w - 80)
    else:
        c.txt(w / 2, 492, f"{n} {'câmera ligada' if n == 1 else 'câmeras ligadas'}", 42, (60, 66, 74), "bold")
    return c.fim()


# ------------------------------------------------------------------ 57: 2.4 GHz x 5 GHz
def wifi_bandas(v, t, prog):
    w, h = 980, 560
    c = Cartao(w, h, "QUAL REDE CHEGA NA CÂMERA?", AZULE)
    c.ret(560, 100, 590, h - 30, (196, 176, 150))      # parede
    for y in range(116, h - 40, 44):
        c.lin([(562, y), (588, y)], (160, 140, 116), 3)
    for j, (nome, cor, alcance, cy) in enumerate((("5 GHz", AZUL, 0.52, 200), ("2.4 GHz", VERDE, 1.0, 410))):
        ent = 0.02 if j == 0 else 0.30
        if prog < ent:
            continue
        _roteador(c, 140, cy + 24, 0.82, led=cor)
        c.txt(140, cy + 82, nome, 40, cor)
        _camera(c, 830, cy + 10, 1.1, led=VERDE if j else VERM)
        larg_max = 740 - 250
        for i in range(9):
            f = ((t * 0.55) + i / 9) % 1
            x = 250 + f * larg_max
            if f <= alcance * (0.62 if j == 0 else 1):
                r = 40 + 14 * f
                c.arco(x - r, cy + 10, r, -32, 32, mix(cor, CLARO, f * 0.45), 11)
        k = min(1.0, pop((prog - ent - 0.12) / 0.1)) if prog > ent + 0.12 else 0
        c.ico("ok" if j else "x", 926, cy - 26, 30 * k)
    return c.fim()


# ------------------------------------------------------------------ 59: lista de acessos
def _usuarios(t, prog, limpa: bool):
    w, h = 900, 580
    c = Cartao(w, h, "QUEM TEM ACESSO", VERDE if limpa else AZULE)
    pessoas = [("Você", "dona", True), ("Mãe", "pode ver", True), ("Instalador", "acesso total", False), ("Ex-namorado", "acesso total", False)]
    for i, (nome, papel, fica) in enumerate(pessoas):
        y = 158 + i * 108
        a = 1.0 if limpa else suave((prog - i * 0.12) / 0.12)
        if a <= 0:
            continue
        saiu = suave((prog - 0.22 - (i - 2) * 0.22) / 0.14) if limpa and not fica else 0.0
        dx = 0 if a >= 1 else (1 - a) * 60
        fundo = mix((240, 243, 247), (252, 226, 222), 1.0 if not fica and saiu < 0.5 else 0.0)
        fundo = mix(fundo, (236, 238, 241), saiu)
        c.rr(36 + dx, y - 44, w - 36, y + 44, 22, fundo)
        cor = CINZA if saiu > 0.5 else (25, 25, 25)
        c.circ(98 + dx, y, 30, VERDE if fica else mix(VERM, (180, 186, 194), saiu))
        c.txt(98 + dx, y, nome[0], 36, CLARO)
        c.txt(152 + dx, y - 14, nome, 40, cor, anchor="lm")
        c.txt(152 + dx, y + 22, "removido" if saiu > 0.5 else papel, 27, CINZA, "bold", "lm")
        if saiu > 0.05:
            c.lin([(148, y - 14), (148 + 250 * saiu, y - 14)], VERM, 6)
        if fica:
            c.ico("ok", w - 92, y, 26)
        else:
            pisca = 1 + 0.12 * math.sin(t * 8) if not limpa else 1
            c.ico("x" if limpa else "!", w - 92, y, 26 * pisca)
    return c.fim()


def usuarios(v, t, prog):
    return _usuarios(t, prog, False)


def usuarios_limpa(v, t, prog):
    return _usuarios(t, prog, True)
