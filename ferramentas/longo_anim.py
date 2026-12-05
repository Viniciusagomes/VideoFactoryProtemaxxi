"""Animações 2D próprias dos vídeos longos (diagramas desenhados em código, na linguagem do carrossel).

Cada clipe com "anim" no roteiro.json troca a foto por um diagrama animado sobre o fundo verde-petróleo:
    "anim": {"tipo": "corrente", "de": 0, "fundo": "06-frente.jpeg", "marcas": {"fonte": "depende da fonte", ...}}
As marcas são trechos da narração; o longo.py converte cada uma no segundo em que a voz diz aquilo
(trechos de fala do áudio + posição do texto), então o desenho acompanha a narração.

Nada aqui é medição: os únicos números são os da ficha técnica e as estimativas da calculadora já usadas no roteiro.
O desenho é feito em 2x e reduzido (bordas suaves).
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

W, H = 1920, 1080
S = 2  # superamostragem
VERDE = (0, 216, 132)
PETROLEO = (5, 25, 27)
BRANCO = (250, 248, 242)
CINZA = (96, 118, 116)
APAGADO = (58, 76, 76)
VERMELHO = (232, 64, 52)
AMBAR = (255, 178, 64)
TELA = (10, 44, 46)


def sv(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ap(t: float, t0: float, d: float = 0.5) -> float:
    """0 -> 1 a partir de t0, em d segundos."""
    return sv((t - t0) / d)


def janela(t: float, a: float, b: float, d: float = 0.4) -> float:
    """Entra em a, sai em b (com fade)."""
    return ap(t, a, d) * (1 - ap(t, b - d, d))


def mix(c1, c2, p):
    return tuple(round(a + (b - a) * p) for a, b in zip(c1, c2))


class D:
    """Pincel em 2x sobre o quadro já com o fundo. Coordenadas em 1x."""

    def __init__(self, base: Image.Image, fonte):
        self.im = base
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.fonte = fonte

    @staticmethod
    def c(cor, a):
        return tuple(cor[:3]) + (round(255 * min(max(a, 0), 1)),)

    def line(self, pts, cor, a=1.0, w=6):
        if a <= 0.01:
            return
        self.d.line([(x * S, y * S) for x, y in pts], fill=self.c(cor, a), width=max(1, round(w * S)), joint="curve")
        r = w * S / 2  # pontas arredondadas
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=self.c(cor, a))

    def rr(self, box, r, cor, a=1.0, w=6, fill=None, fa=1.0):
        if a <= 0.01:
            return
        b = [v * S for v in box]
        self.d.rounded_rectangle(b, r * S, fill=self.c(fill, a * fa) if fill else None,
                                 outline=self.c(cor, a) if cor else None, width=round(w * S) if cor else 0)

    def circ(self, cx, cy, r, cor, a=1.0, w=6, fill=None, fa=1.0):
        if a <= 0.01:
            return
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                       fill=self.c(fill, a * fa) if fill else None, outline=self.c(cor, a) if cor else None,
                       width=round(w * S) if cor else 0)

    def elip(self, box, cor, a=1.0, w=6):
        if a > 0.01:
            self.d.ellipse([v * S for v in box], outline=self.c(cor, a), width=round(w * S))

    def arco(self, cx, cy, r, a0, a1, cor, a=1.0, w=6):
        if a > 0.01:
            self.d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], a0, a1, fill=self.c(cor, a), width=round(w * S))

    def poly(self, pts, fill, a=1.0):
        if a > 0.01:
            self.d.polygon([(x * S, y * S) for x, y in pts], fill=self.c(fill, a))

    def txt(self, x, y, s, tam, cor, a=1.0, peso="Bold", anchor="mm"):
        if a > 0.01 and s:
            self.d.text((x * S, y * S), s, font=self.fonte(round(tam * S), peso), fill=self.c(cor, a), anchor=anchor)

    def larg(self, s, tam, peso="Bold"):
        return self.fonte(round(tam * S), peso).getlength(s) / S

    # ------------------------------------------------------------ marcas visuais
    def xis(self, cx, cy, r, cor=VERMELHO, a=1.0, w=9):
        self.line([(cx - r, cy - r), (cx + r, cy + r)], cor, a, w)
        self.line([(cx - r, cy + r), (cx + r, cy - r)], cor, a, w)

    def check(self, cx, cy, r, cor=VERDE, a=1.0, w=9):
        self.line([(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.7)], cor, a, w)

    def halo(self, cx, cy, r, cor, a=1.0):
        """Brilho suave atrás de um elemento ligado."""
        for i, f in enumerate((1.0, 0.72, 0.5)):
            self.circ(cx, cy, r * f, None, a * (0.05 + 0.03 * i), fill=cor)

    def fluxo(self, p0, p1, t, cor, a=1.0, ativo=True, w=7, vel=140.0):
        """Linha de energia: trilho apagado + traços andando no sentido p0 -> p1."""
        (x0, y0), (x1, y1) = p0, p1
        self.line([p0, p1], APAGADO, a * 0.9, w)
        if not ativo or a <= 0.01:
            return
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1:
            return
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        passo, traco = 46.0, 20.0
        s = (t * vel) % passo - passo
        while s < L:
            a0, a1 = max(s, 0), min(s + traco, L)
            if a1 > a0:
                self.line([(x0 + ux * a0, y0 + uy * a0), (x0 + ux * a1, y0 + uy * a1)], cor, a, w)
            s += passo

    def elos(self, x0, x1, y, cor, a=1.0, quebra=0.0, cor_quebra=VERMELHO):
        """Ligação desenhada como corrente (elos alternados); quebra abre o elo do meio."""
        n = max(3, int((x1 - x0) / 44))
        passo = (x1 - x0) / n
        meio = n // 2
        for i in range(n):
            cx = x0 + passo * (i + 0.5)
            dy = 0
            c = cor
            if quebra > 0 and abs(i - meio) <= 0:
                continue
            if quebra > 0:
                lado = -1 if i < meio else 1
                dy = lado * 10 * quebra if abs(i - meio) == 1 else 0
                c = mix(cor, cor_quebra, quebra) if abs(i - meio) == 1 else cor
            if i % 2 == 0:
                self.elip([cx - passo * 0.62, y - 15 + dy, cx + passo * 0.62, y + 15 + dy], c, a, 5)
            else:
                self.line([(cx - passo * 0.45, y + dy), (cx + passo * 0.45, y + dy)], c, a, 6)


# ------------------------------------------------------------------ ícones (traço, 2D)
def _p(cx, cy, k):
    return lambda x, y: (cx + x * k, cy + y * k)


def ic_camera(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-72, -32), *p(38, 26)], 14 * k, cor, a, 6 * k)
    d.rr([*p(38, -25), *p(64, 19)], 6 * k, cor, a, 6 * k)
    d.line([p(-18, 26), p(-18, 60)], cor, a, 6 * k)
    d.line([p(-50, 62), p(14, 62)], cor, a, 6 * k)
    d.circ(*p(-50, -12), 6 * k, None, a, fill=led or cor)


def ic_gravador(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-88, -30), *p(88, 30)], 10 * k, cor, a, 6 * k)
    for i in range(3):
        d.circ(*p(-62 + i * 20, 0), 5.5 * k, None, a, fill=(led or cor) if i == 0 else cor)
    for i in range(5):
        d.line([p(14 + i * 14, -14), p(14 + i * 14, 14)], cor, a, 4 * k)
    d.line([p(-70, 30), p(-70, 40)], cor, a, 6 * k)
    d.line([p(70, 30), p(70, 40)], cor, a, 6 * k)


def ic_switch(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-88, -26), *p(88, 26)], 8 * k, cor, a, 6 * k)
    for i in range(5):
        d.rr([*p(-66 + i * 28, -8), *p(-50 + i * 28, 10)], 2 * k, cor, a, 4 * k)
    d.circ(*p(74, -12), 5 * k, None, a, fill=led or cor)


def ic_roteador(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-76, -6), *p(76, 36)], 12 * k, cor, a, 6 * k)
    d.line([p(-48, -6), p(-60, -62)], cor, a, 6 * k)
    d.line([p(48, -6), p(60, -62)], cor, a, 6 * k)
    for i in range(4):
        d.circ(*p(-42 + i * 28, 15), 5 * k, None, a, fill=(led or cor) if i < 2 else cor)


def ic_internet(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.circ(cx, cy, 56 * k, cor, a, 6 * k)
    d.elip([*p(-24, -56), *p(24, 56)], cor, a, 5 * k)
    d.line([p(-54, -18), p(54, -18)], cor, a, 5 * k)
    d.line([p(-54, 18), p(54, 18)], cor, a, 5 * k)
    d.line([p(0, -56), p(0, 56)], cor, a, 5 * k)


def ic_celular(d: D, cx, cy, cor, a=1.0, k=1.0, led=None, tela=None):
    p = _p(cx, cy, k)
    d.rr([*p(-40, -72), *p(40, 72)], 13 * k, cor, a, 6 * k)
    d.rr([*p(-27, -52), *p(27, 46)], 4 * k, None, a, fill=tela or TELA)
    d.circ(*p(0, 59), 4 * k, None, a, fill=cor)


def ic_nobreak(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-58, -84), *p(58, 84)], 12 * k, cor, a, 6 * k)
    d.circ(*p(0, -50), 13 * k, cor, a, 5 * k)
    d.line([p(0, -62), p(0, -50)], cor, a, 5 * k)
    d.poly([p(8, -18), p(-18, 22), p(-2, 22), p(-10, 54), p(18, 10), p(2, 10), p(10, -18)], led or cor, a)


def ic_tomada(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    """Tomada brasileira (NBR 14136): espelho, rebaixo e três furos."""
    p = _p(cx, cy, k)
    d.rr([*p(-66, -66), *p(66, 66)], 16 * k, cor, a, 6 * k)
    d.circ(cx, cy, 40 * k, cor, a, 5 * k)
    d.circ(*p(-15, -6), 6.5 * k, None, a, fill=cor)
    d.circ(*p(15, -6), 6.5 * k, None, a, fill=cor)
    d.circ(*p(0, 17), 6.5 * k, None, a, fill=cor)


def ic_bateria(d: D, cx, cy, cor, a=1.0, k=1.0, led=None, nivel=1.0, cor_nivel=None):
    p = _p(cx, cy, k)
    d.rr([*p(-28, -52), *p(-12, -40)], 3 * k, None, a, fill=cor)
    d.rr([*p(12, -52), *p(28, -40)], 3 * k, None, a, fill=cor)
    d.rr([*p(-62, -40), *p(62, 40)], 10 * k, cor, a, 6 * k)
    if nivel > 0.01:
        x1 = -50 + 100 * min(nivel, 1)
        d.rr([*p(-50, -28), *p(x1, 28)], 5 * k, None, a, fill=cor_nivel or cor, fa=0.85)


def ic_medidor(d: D, cx, cy, cor, a=1.0, k=1.0, led=None, visor="- - -  W", brilho=0.0):
    p = _p(cx, cy, k)
    d.rr([*p(-60, -92), *p(60, 92)], 18 * k, cor, a, 6 * k)
    d.rr([*p(-44, -70), *p(44, -18)], 6 * k, cor, a, 4 * k, fill=mix(TELA, VERDE, 0.25 * brilho), fa=1)
    d.txt(cx, cy - 44 * k, visor, 24 * k, mix(BRANCO, VERDE, brilho), a, "SemiBold")
    d.circ(*p(0, 36), 30 * k, cor, a, 5 * k)
    d.circ(*p(-11, 32), 5 * k, None, a, fill=cor)
    d.circ(*p(11, 32), 5 * k, None, a, fill=cor)
    d.circ(*p(0, 48), 5 * k, None, a, fill=cor)


def ic_regua(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-150, -30), *p(150, 30)], 14 * k, cor, a, 6 * k)
    for i in range(4):
        d.circ(*p(-96 + i * 56, 0), 17 * k, cor, a, 4 * k)
    d.circ(*p(130, 0), 6 * k, None, a, fill=led or cor)


def ic_calculadora(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-50, -70), *p(50, 70)], 12 * k, cor, a, 6 * k)
    d.rr([*p(-34, -54), *p(34, -24)], 4 * k, cor, a, 4 * k)
    for i in range(3):
        for j in range(3):
            d.rr([*p(-34 + i * 25, -10 + j * 25), *p(-18 + i * 25, 6 + j * 25)], 3 * k, None, a, fill=cor)


def ic_lua(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    pts = []
    for i in range(41):
        ang = math.radians(-120 + 240 * i / 40)
        pts.append((cx + 46 * k * math.cos(ang + math.pi / 2), cy + 46 * k * math.sin(ang + math.pi / 2) * -1))
    for i in range(41):
        ang = math.radians(120 - 240 * i / 40)
        pts.append((cx + 14 * k + 38 * k * math.cos(ang + math.pi / 2), cy - 8 * k + 38 * k * math.sin(ang + math.pi / 2) * -1))
    d.poly(pts, cor, a)


def ic_motor(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    d.circ(cx, cy, 52 * k, cor, a, 6 * k)
    d.txt(cx, cy + 2 * k, "M", 56 * k, cor, a)


def ic_impressora(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-36, -60), *p(36, -20)], 3 * k, cor, a, 5 * k)
    d.rr([*p(-66, -24), *p(66, 34)], 10 * k, cor, a, 6 * k)
    d.rr([*p(-36, 20), *p(36, 60)], 3 * k, cor, a, 5 * k)
    d.circ(*p(46, -6), 5 * k, None, a, fill=cor)


def ic_fonte(d: D, cx, cy, cor, a=1.0, k=1.0, led=None, rotulo=""):
    p = _p(cx, cy, k)
    d.rr([*p(-62, -42), *p(62, 42)], 10 * k, cor, a, 6 * k)
    if rotulo:
        d.txt(cx, cy + 2 * k, rotulo, 34 * k, cor, a)
    else:
        d.poly([p(6, -26), p(-16, 6), p(-2, 6), p(-8, 28), p(16, -4), p(2, -4), p(8, -26)], led or cor, a)


def ic_monitor(d: D, cx, cy, cor, a=1.0, k=1.0, led=None):
    p = _p(cx, cy, k)
    d.rr([*p(-90, -60), *p(90, 50)], 8 * k, cor, a, 6 * k)
    d.line([p(0, 50), p(0, 72)], cor, a, 6 * k)
    d.line([p(-34, 74), p(34, 74)], cor, a, 6 * k)


def ic_relogio(d: D, cx, cy, cor, a=1.0, k=1.0, led=None, ang=0.0):
    d.circ(cx, cy, 50 * k, cor, a, 6 * k)
    d.line([(cx - 10 * k, cy - 64 * k), (cx + 10 * k, cy - 64 * k)], cor, a, 6 * k)
    d.line([(cx, cy - 58 * k), (cx, cy - 50 * k)], cor, a, 6 * k)
    d.line([(cx, cy), (cx + 34 * k * math.sin(ang), cy - 34 * k * math.cos(ang))], cor, a, 6 * k)
    d.circ(cx, cy, 6 * k, None, a, fill=cor)


ICONES = {"camera": ic_camera, "gravador": ic_gravador, "switch": ic_switch, "roteador": ic_roteador,
          "internet": ic_internet, "celular": ic_celular, "nobreak": ic_nobreak, "tomada": ic_tomada,
          "bateria": ic_bateria, "fonte": ic_fonte}


def no(d: D, nome, cx, cy, ligado: float, a=1.0, k=1.0, rotulo="", dy_rot=104, halo=True, **kw):
    """Ícone de equipamento: aceso (verde, LED verde) <-> apagado (cinza)."""
    cor = mix(APAGADO, BRANCO, ligado)
    led = mix(APAGADO, VERDE, ligado)
    if halo and ligado > 0.02:
        d.halo(cx, cy, 120 * k, VERDE, a * ligado)
    ICONES[nome](d, cx, cy, cor, a, k, led=led, **kw)
    if rotulo:
        d.txt(cx, cy + dy_rot * k, rotulo, 30, mix(CINZA, BRANCO, ligado), a, "SemiBold")


# ------------------------------------------------------------------ cenas
def cena_apagao(d: D, t, m, c):
    """C01: monitor com 4 câmeras e REC; a luz cai, a tela apaga e o gravador para."""
    cx, cy = 1120, 560
    apaga, grav, nada = m["apaga"], m["grav"], m["nada"]
    entra = ap(t, 0, 0.8)
    # oscilação antes de apagar
    pisca = 1.0
    if apaga - 0.35 <= t < apaga + 0.25:
        pisca = 0.35 if int((t - apaga) * 18) % 2 else 1.0
    tela_on = (1 - ap(t, apaga + 0.15, 0.35)) * pisca
    x0, y0, x1, y1 = cx - 470, cy - 280, cx + 470, cy + 250
    d.rr([x0 - 18, y0 - 18, x1 + 18, y1 + 18], 18, mix(APAGADO, BRANCO, 0.85), entra, 7, fill=(4, 12, 13), fa=1)
    d.line([(cx, y1 + 18), (cx, y1 + 70)], mix(APAGADO, BRANCO, 0.85), entra, 8)
    d.line([(cx - 110, y1 + 74), (cx + 110, y1 + 74)], mix(APAGADO, BRANCO, 0.85), entra, 8)
    # 4 câmeras (desenhos simples: casa, portão, rua, garagem)
    tw, th = (x1 - x0 - 12) / 2, (y1 - y0 - 12) / 2
    for i in range(4):
        tx, ty = x0 + (i % 2) * (tw + 12), y0 + (i // 2) * (th + 12)
        a = entra * tela_on
        d.rr([tx, ty, tx + tw, ty + th], 4, None, a, fill=(16, 58, 58))
        lc = mix((16, 58, 58), (150, 200, 190), 0.75)
        mx, my = tx + tw / 2, ty + th / 2 + 20
        if i == 0:  # casa
            d.line([(mx - 110, my + 70), (mx - 110, my - 10), (mx, my - 90), (mx + 110, my - 10), (mx + 110, my + 70), (mx - 110, my + 70)], lc, a, 5)
            d.rr([mx - 25, my + 10, mx + 25, my + 70], 3, lc, a, 5)
        elif i == 1:  # portão
            for j in range(9):
                d.line([(mx - 160 + j * 40, my - 70), (mx - 160 + j * 40, my + 80)], lc, a, 5)
            d.line([(mx - 170, my - 70), (mx + 170, my - 70)], lc, a, 6)
        elif i == 2:  # rua
            d.line([(mx - 40, my - 90), (mx - 220, my + 90)], lc, a, 5)
            d.line([(mx + 40, my - 90), (mx + 220, my + 90)], lc, a, 5)
            for j in range(3):
                d.line([(mx, my - 70 + j * 60), (mx, my - 40 + j * 60)], lc, a, 5)
        else:  # garagem com carro
            d.rr([mx - 120, my - 20, mx + 120, my + 50], 18, lc, a, 5)
            d.line([(mx - 70, my - 20), (mx - 40, my - 70), (mx + 50, my - 70), (mx + 80, my - 20)], lc, a, 5)
            d.circ(mx - 70, my + 52, 22, lc, a, 5)
            d.circ(mx + 70, my + 52, 22, lc, a, 5)
        d.txt(tx + 18, ty + 26, f"CAM {i + 1}", 20, (190, 220, 212), a, "SemiBold", "lm")
    # REC + relógio (para quando o gravador para)
    t_rec = min(t, grav + 0.2)
    rec_on = 1 - ap(t, grav, 0.3)
    seg = int(t_rec) + 7
    rel = f"22:41:{seg:02d}"
    blink = 1.0 if int(t * 2) % 2 == 0 else 0.25
    d.circ(x1 - 168, y0 + 30, 9, None, entra * tela_on, fill=mix(CINZA, VERMELHO, rec_on * blink))
    d.txt(x1 - 150, y0 + 30, "REC", 24, BRANCO, entra * tela_on, "SemiBold", "lm")
    d.txt(x1 - 20, y0 + 30, rel, 24, BRANCO, entra * tela_on, "SemiBold", "rm")
    # tela apagada: mensagem
    off = ap(t, apaga + 0.35, 0.4)
    d.txt(cx, cy - 18, "SEM SINAL", 56, (110, 130, 128), off * (1 - ap(t, nada, 0.4)))
    d.txt(cx, cy - 30, "NADA ESTÁ", 74, VERMELHO, ap(t, nada, 0.4))
    d.txt(cx, cy + 50, "SENDO GRAVADO", 74, VERMELHO, ap(t, nada, 0.4))
    # gravador embaixo
    no(d, "gravador", cx, y1 + 150, 1 - ap(t, grav, 0.3), entra, 1.0, "", halo=False)
    d.txt(cx + 120, y1 + 150, "GRAVADOR", 26, mix(CINZA, BRANCO, 1 - ap(t, grav, 0.3)), entra, "SemiBold", "lm")


def cena_sistema_apaga(d: D, t, m, c):
    """C04 (depois do take): os 4 equipamentos apagam um a um; resultado: sem gravação e sem acesso."""
    t0 = c["anim"]["_de"]
    xs = [330, 750, 1170, 1590]
    nomes = [("camera", "Câmera"), ("gravador", "Gravador"), ("switch", "Fonte / switch"), ("roteador", "Roteador")]
    desliga = [m.get("camera", t0 - 10), m.get("gravador", t0 - 10), m["fonte"] + 0.3, m["roteador"] + 0.4]
    y = 560
    for i, ((nome, rot), x) in enumerate(zip(nomes, xs)):
        a = ap(t, t0 + i * 0.12, 0.45)
        lig = 1 - ap(t, desliga[i], 0.35)
        no(d, nome, x, y, lig, a, 1.15, rot.upper(), dy_rot=110)
        d.xis(x + 86, y - 70, 16, VERMELHO, a * ap(t, desliga[i] + 0.2, 0.3), 7)
    # celular ligado ao roteador: perde a imagem
    r = ap(t, m["resultado"], 0.5)
    d.txt(960, 850, "SEM GRAVAÇÃO", 64, VERMELHO, ap(t, m["sem_grav"], 0.4), "Bold", "rm")
    d.txt(1000, 850, "SEM ACESSO REMOTO", 64, VERMELHO, ap(t, m["sem_acesso"], 0.4), "Bold", "lm")
    d.line([(980, 818), (980, 882)], CINZA, r, 4)


def cena_corrente(d: D, t, m, c):
    """C05: o sistema como corrente; um elo apaga e tudo para; o nobreak segura; sem o roteador, nada no celular."""
    y = 560
    xs = [230, 530, 830, 1130, 1430, 1730]
    nomes = [("camera", "Câmera"), ("fonte", "Fonte"), ("gravador", "Gravador"), ("roteador", "Roteador"),
             ("internet", "Internet"), ("celular", "Celular")]
    aparece = [m["camera"], m["camera"] + 0.6, m["gravador"], m["roteador"], m["roteador"] + 0.5, m["roteador"] + 1.0]
    quebra = ap(t, m["elo"], 0.5) * (1 - ap(t, m["nobreak"] + 0.6, 0.5))
    apagado_corrente = ap(t, m["elo"] + 0.5, 0.8) * (1 - ap(t, m["nobreak"] + 0.6, 0.6))
    rot_off = ap(t, m["sem_rot"], 0.5)
    # o que depende do roteador apaga no fim
    lig = []
    for i in range(6):
        v = 1 - apagado_corrente
        if i >= 3:
            v *= 1 - rot_off
        lig.append(v)
    # elos entre os nós
    for i in range(5):
        a = ap(t, aparece[i + 1], 0.5)
        corl = mix(APAGADO, VERDE, min(lig[i], lig[i + 1]))
        q = quebra if i == 1 else 0.0
        d.elos(xs[i] + 84, xs[i + 1] - 84, y, corl, a, q)
    for i, ((nome, rot), x) in enumerate(zip(nomes, xs)):
        a = ap(t, aparece[i], 0.5)
        kw = {}
        if nome == "celular":
            kw["tela"] = mix(TELA, (30, 110, 90), lig[i])
        no(d, nome, x, y, lig[i], a, 0.95, rot.upper(), dy_rot=118, **kw)
    # celular sem imagem
    d.xis(xs[5], y - 4, 20, VERMELHO, ap(t, m["sem_rot"] + 0.5, 0.4), 7)
    # nobreak embaixo, alimentando fonte, gravador e roteador
    nb = ap(t, m["nobreak"], 0.6)
    if nb > 0.01:
        nx, ny = 830, 905
        no(d, "nobreak", nx, ny, 1.0, nb, 0.78, "", halo=True)
        d.txt(nx + 70, ny, "NOBREAK", 34, VERDE, nb, "Bold", "lm")
        bus_y = ny - 120
        alvos = [(530, 1.0), (830, 1.0), (1130, 1 - rot_off)]
        d.line([(530, bus_y), (1130, bus_y)], APAGADO, nb, 6)
        for x, v in alvos:
            d.fluxo((x, bus_y), (x, y + 150), t, VERDE, nb, ativo=v > 0.5)
        d.fluxo((nx, ny - 66), (nx, bus_y), t, VERDE, nb)
        d.fluxo((nx, bus_y), (530, bus_y), t, VERDE, nb)
        d.fluxo((nx, bus_y), (1130, bus_y), t, VERDE, nb, ativo=rot_off < 0.5)
        d.xis(1130, bus_y + 60, 16, VERMELHO, ap(t, m["sem_rot"], 0.4), 7)
    # o gravador continua gravando
    g = ap(t, m["gravando"], 0.4)
    d.circ(830, y - 78, 8, None, g, fill=VERMELHO if int(t * 2) % 2 == 0 else (120, 40, 36))
    d.txt(846, y - 78, "GRAVANDO", 24, BRANCO, g, "SemiBold", "lm")


def _onda(d: D, x0, y0, larg, alt, prog, cor, a, quadrada=False, ciclos=2.0):
    pts = []
    n = 160
    for i in range(int(n * prog) + 1):
        f = i / n
        ph = f * ciclos * 2 * math.pi
        if quadrada:  # semissenoidal (retangular com degrau no zero)
            s = math.sin(ph)
            v = 1.0 if s > 0.38 else (-1.0 if s < -0.38 else 0.0)
        else:
            v = math.sin(ph)
        pts.append((x0 + f * larg, y0 - v * alt / 2))
    if len(pts) > 1:
        d.line(pts, cor, a, 7)


def cena_va(d: D, t, m, c):
    """C08: VA x watts com a barra de 300 W; onda senoidal x semissenoidal; usos previstos e o que não ligar."""
    f1 = 1 - ap(t, m["onda"] - 0.4, 0.4)
    f2 = janela(t, m["onda"], m["usos"])
    f3 = janela(t, m["usos"], m["avisa"])
    f4 = ap(t, m["avisa"], 0.4)
    # 1) a conta
    if f1 > 0.01:
        y = 500
        d.txt(560, y, "600 VA", 120, BRANCO, f1 * ap(t, m["va"], 0.4))
        ne = f1 * ap(t, m["nao"], 0.3) * (1 - ap(t, m["fator"], 0.3))
        d.line([(870, y - 14), (940, y - 14)], VERMELHO, ne, 9)
        d.line([(870, y + 14), (940, y + 14)], VERMELHO, ne, 9)
        d.line([(890, y + 40), (920, y - 40)], VERMELHO, ne, 9)
        d.txt(1210, y, "600 W", 120, VERMELHO, ne)
        fa = f1 * ap(t, m["fator"] + 0.35, 0.3)
        d.line([(880, y - 22), (924, y + 22)], BRANCO, fa, 8)
        d.line([(880, y + 22), (924, y - 22)], BRANCO, fa, 8)
        d.txt(1110, y, "0,5", 120, BRANCO, fa)
        d.txt(1110, y + 86, "fator de potência", 28, CINZA, fa, "SemiBold")
        ig = f1 * ap(t, m["w300"], 0.3)
        d.line([(1300, y - 14), (1360, y - 14)], BRANCO, ig, 8)
        d.line([(1300, y + 14), (1360, y + 14)], BRANCO, ig, 8)
        d.txt(1580, y, "300 W", 120, VERDE, f1 * ap(t, m["w300"], 0.3))
        # barra de capacidade
        b = f1 * ap(t, m["some"], 0.5)
        bx0, bx1, by = 360, 1560, 790
        d.rr([bx0, by - 34, bx1, by + 34], 34, CINZA, b, 4)
        d.txt(bx0, by + 72, "0 W", 28, CINZA, b, "SemiBold")
        d.line([(bx1, by - 60), (bx1, by + 60)], VERMELHO, b, 6)
        d.txt(bx1, by + 92, "LIMITE 300 W", 28, VERMELHO, b, "SemiBold")
        blocos = ["Gravador", "Câmeras", "Switch", "Roteador"]
        x = bx0 + 8
        for i, nome in enumerate(blocos):
            g = b * ap(t, m["some"] + 0.5 + i * 0.45, 0.35)
            w = 150
            d.rr([x, by - 26, x + w - 6, by + 26], 26, None, g, fill=mix(VERDE, PETROLEO, 0.18 * i))
            d.txt(x + (w - 6) / 2, by, nome, 24, PETROLEO, g, "Bold")
            x += w
        fo = b * ap(t, m["abaixo"], 0.4)
        d.line([(x + 10, by - 52), (x + 10, by - 70), (bx1 - 14, by - 70), (bx1 - 14, by - 52)], VERDE, fo, 5)
        d.txt((x + bx1) / 2, by - 100, "FOLGA", 34, VERDE, fo)
    # 2) as ondas
    if f2 > 0.01:
        y = 640
        d.txt(560, 420, "NA TOMADA", 34, CINZA, f2, "SemiBold")
        d.txt(560, 860, "Senoidal", 52, BRANCO, f2)
        d.line([(260, y), (860, y)], APAGADO, f2, 3)
        _onda(d, 260, y, 600, 300, ap(t, m["onda"] + 0.2, 1.6), BRANCO, f2)
        d.txt(1360, 420, "NO MODO BATERIA", 34, VERDE, f2 * ap(t, m["semi"] - 0.4, 0.4), "SemiBold")
        d.txt(1360, 860, "Semissenoidal", 52, VERDE, f2 * ap(t, m["semi"], 0.4))
        d.line([(1060, y), (1660, y)], APAGADO, f2, 3)
        _onda(d, 1060, y, 600, 300, ap(t, m["semi"], 1.6), VERDE, f2 * ap(t, m["semi"] - 0.2, 0.3), quadrada=True)
    # 3) usos previstos
    if f3 > 0.01:
        itens = [("camera", "Câmera", "camera"), ("gravador", "Gravador", "gravador_u"), ("roteador", "Roteador", "roteador_u"), ("switch", "Switch", "switch_u")]
        for i, (nome, rot, k) in enumerate(itens):
            x = 420 + i * 360
            a = f3 * ap(t, m.get(k, m["usos"]) if k != "camera" else m["usos"], 0.35)
            no(d, nome, x, 600, 1.0, a, 1.0, rot.upper(), dy_rot=120)
            d.check(x + 70, 470, 22, VERDE, a, 8)
    # 4) não ligar
    if f4 > 0.01:
        itens = [(ic_motor, "Motor", "motor"), (ic_impressora, "Impressora laser", "laser"), (None, "Fonte com PFC", "pfc")]
        for i, (fn, rot, k) in enumerate(itens):
            x = 520 + i * 440
            a = f4 * ap(t, m[k], 0.35)
            if fn:
                fn(d, x, 600, BRANCO, a, 1.3)
            else:
                ic_fonte(d, x, 600, BRANCO, a, 1.3, rotulo="PFC")
            d.txt(x, 740, rot.upper(), 30, BRANCO, a, "SemiBold")
            d.xis(x, 600, 82, VERMELHO, a * ap(t, m[k] + 0.25, 0.3), 12)


def cena_modos(d: D, t, m, c):
    """C11: modo rede (carrega e regula) -> luz cai (bateria em < 8 ms) -> luz volta (religa e recarrega até 10 h)."""
    cai, volta = m["cai"], m["volta"]
    sem_rede = ap(t, cai, 0.25) * (1 - ap(t, volta, 0.4))
    tx, nx, sx, y = 330, 960, 1580, 540
    by = 850
    a = ap(t, 0, 0.6)
    # tomada
    no(d, "tomada", tx, y, 1 - sem_rede, a, 1.0, "REDE ELÉTRICA", dy_rot=112)
    d.xis(tx, y, 50, VERMELHO, a * sem_rede, 10)
    # nobreak
    no(d, "nobreak", nx, y, 1.0, a, 1.05, "")
    d.txt(nx + 78, y + 112, "NOBREAK", 30, BRANCO, a, "SemiBold", "lm")
    # sistema
    no(d, "gravador", sx, y - 70, 1.0, a, 0.85, "", halo=False)
    no(d, "camera", sx - 40, y + 50, 1.0, a, 0.8, "", halo=False)
    no(d, "roteador", sx + 100, y + 70, 1.0, a, 0.6, "", halo=False)
    d.halo(sx, y, 150, VERDE, a)
    d.txt(sx, y + 150, "SISTEMA LIGADO", 30, BRANCO, a, "SemiBold")
    # fluxos
    d.fluxo((tx + 80, y), (nx - 78, y), t, VERDE, a, ativo=sem_rede < 0.5)
    d.fluxo((nx + 78, y), (sx - 150, y), t, VERDE, a, ativo=True)
    # bateria: carrega (desce) no modo rede, alimenta (sobe) no modo bateria
    descarga = (t - cai) / 40 if cai <= t < volta else (volta - cai) / 40 if t >= volta else 0
    recarga = ap(t, volta + 1.0, 14.0) * 0.22 if t >= volta else 0
    nivel = max(0.0, 1.0 - descarga) + recarga
    cor_niv = mix(VERDE, AMBAR, sem_rede)
    ic_bateria(d, nx, by, BRANCO, a, 0.95, nivel=min(nivel, 1.0), cor_nivel=cor_niv)
    d.txt(nx + 90, by, "BATERIA 12 V · 7 Ah", 28, CINZA, a, "SemiBold", "lm")
    if sem_rede > 0.5:
        d.fluxo((nx, by - 52), (nx, y + 92), t, AMBAR, a)
    else:
        d.fluxo((nx, y + 92), (nx, by - 52), t, VERDE, a, vel=60)
    # modo
    modo = "MODO BATERIA" if sem_rede > 0.5 else "MODO REDE"
    d.txt(nx, y - 140, modo, 40, AMBAR if sem_rede > 0.5 else VERDE, a)
    # < 8 ms
    r = janela(t, m["ms"], volta, 0.4)
    ic_relogio(d, 1330, 330, BRANCO, r, 0.7, ang=min((t - m["ms"]) * 6, 2.0) if t > m["ms"] else 0)
    d.txt(1395, 330, "< 8 ms", 60, AMBAR, r, "Bold", "lm")
    # recarga até 10 h
    rc = ap(t, m["dezh"], 0.4)
    d.txt(nx - 90, by, "RECARGA: ATÉ 10 h", 28, VERDE, rc, "SemiBold", "rm")


def cena_autonomia(d: D, t, m, c):
    """C12: consumo -> tempo; barras das estimativas (calculadora) e o que manda: o consumo do conjunto."""
    f0 = 1 - ap(t, m["padrao"] - 0.4, 0.4)
    f1 = janela(t, m["padrao"], m["manda"] + 0.2)
    f2 = ap(t, m["manda"], 0.4)
    if f0 > 0.01:
        d.txt(620, 600, "CONSUMO", 88, BRANCO, f0 * ap(t, m["consumo"], 0.4))
        d.txt(620, 680, "em watts", 40, CINZA, f0 * ap(t, m["consumo"], 0.4), "SemiBold")
        d.line([(860, 600), (1080, 600)], VERDE, f0 * ap(t, m["consumo"] + 0.4, 0.4), 8)
        d.poly([(1080, 578), (1116, 600), (1080, 622)], VERDE, f0 * ap(t, m["consumo"] + 0.4, 0.4))
        d.txt(1360, 600, "TEMPO", 88, VERDE, f0 * ap(t, m["consumo"] + 0.6, 0.4))
        d.txt(1360, 680, "no ar", 40, CINZA, f0 * ap(t, m["consumo"] + 0.6, 0.4), "SemiBold")
    if f1 > 0.01:
        x0, esc = 640, 42.0  # px por minuto
        linhas = [(480, "8 câmeras · 55 W", 22, "padrao", "ESTIMATIVA"), (700, "6 câmeras · 52 W", 23, "comp", "ILUSTRATIVO")]
        for y, rot, mins, k, tag in linhas:
            a = f1 * ap(t, m[k], 0.4)
            p = ap(t, m[k] + 0.3, 1.4)
            d.txt(x0 - 40, y, rot, 44, BRANCO, a, "SemiBold", "rm")
            d.rr([x0, y - 38, x0 + 25 * esc, y + 38], 38, APAGADO, a, 3)
            d.rr([x0, y - 38, x0 + max(76, mins * esc * p), y + 38], 38, None, a, fill=VERDE if k == "padrao" else (150, 200, 185))
            d.txt(x0 + 25 * esc + 36, y, f"~{round(mins * p)} min", 60, BRANCO, a * ap(t, m[k] + 0.3, 0.3), "Bold", "lm")
            d.txt(x0 + 22, y + 66, tag, 24, CINZA, a, "SemiBold", "lm")
        r = f1 * ap(t, m["repara"], 0.4)
        d.txt(960, 900, "2 câmeras a menos: quase o mesmo tempo", 44, VERDE, r)
    if f2 > 0.01:
        itens = [("gravador", "Gravador"), ("switch", "Fonte / switch"), ("roteador", "Roteador"), ("camera", "Câmeras")]
        cx, cy = 1360, 620
        for i, (nome, rot) in enumerate(itens):
            x, y = 470, 360 + i * 175
            a = f2 * ap(t, m["manda"] + 0.3 + i * 0.35, 0.35)
            no(d, nome, x, y, 1.0, a, 0.72, "", halo=False)
            d.txt(x + 100, y, rot.upper(), 28, BRANCO, a, "SemiBold", "lm")
            d.fluxo((x + 340, y), (cx - 150, cy + (y - cy) * 0.25), t, VERDE, a, vel=110)
        a = f2 * ap(t, m["manda"] + 1.5, 0.5)
        d.halo(cx, cy, 200, VERDE, a)
        d.circ(cx, cy, 140, VERDE, a, 8)
        d.txt(cx, cy - 18, "W", 120, VERDE, a)
        d.txt(cx, cy + 80, "DO CONJUNTO", 28, BRANCO, a, "SemiBold")
        q = f2 * ap(t, m["meca"], 0.4)
        d.txt(cx, cy + 220, "Descubra o seu", 44, BRANCO, q)


def cena_medir(d: D, t, m, c):
    """C13 (guia, sem leitura): tomada -> medidor -> régua com o sistema; ler à noite; calculadora; folga."""
    p1 = ap(t, m["p1"], 0.7)
    # medidor: grande no centro na apresentação, depois vai para a posição da montagem
    mx, my, mk = 960 + (600 - 960) * p1, 600 + (560 - 600) * p1, 1.6 + (1.0 - 1.6) * p1
    a0 = ap(t, 0.3, 0.6)
    ler = ap(t, m["p3"], 0.4) * (1 - ap(t, m["p4"] + 0.5, 0.4))
    pulso = 0.5 + 0.5 * math.sin(t * 5)
    ic_medidor(d, mx, my, BRANCO, a0, mk, brilho=ler * pulso)
    d.txt(mx, my + 140 * mk, "MEDIDOR DE ENERGIA DE TOMADA", 30, VERDE, a0 * (1 - p1), "SemiBold")
    entre = ap(t, m["entre"], 0.4) * (1 - p1)
    d.txt(mx - 250, my, "tomada", 34, CINZA, entre, "SemiBold", "rm")
    d.txt(mx + 250, my, "aparelho", 34, CINZA, entre, "SemiBold", "lm")
    d.line([(mx - 230, my + 40), (mx - 130, my + 40)], CINZA, entre, 5)
    d.line([(mx + 130, my + 40), (mx + 230, my + 40)], CINZA, entre, 5)
    # passo 1: tomada da parede
    tx, ty = 250, 560
    ic_tomada(d, tx, ty, BRANCO, p1, 1.0)
    d.txt(tx, ty + 104, "PAREDE", 26, CINZA, p1, "SemiBold")
    d.fluxo((tx + 70, ty), (mx - 62, my), t, VERDE, p1 * ap(t, m["p1"] + 0.6, 0.4))
    # passo 2: régua e o sistema
    p2 = ap(t, m["p2"], 0.5)
    rx, ry = 980, 760
    ic_regua(d, rx, ry, BRANCO, p2, 0.9, led=VERDE)
    d.txt(rx, ry + 60, "RÉGUA", 26, CINZA, p2, "SemiBold")
    d.line([(mx, my + 92), (mx, ry), (rx - 140, ry)], BRANCO, p2, 6)
    devs = [("gravador", 1500, 420, "gravador"), ("switch", 1500, 600, "switch"), ("roteador", 1500, 790, "roteador")]
    for nome, x, y, k in devs:
        a = ap(t, m[k], 0.4)
        no(d, nome, x, y, 1.0, a, 0.78, "", halo=False)
        d.line([(rx + 60, ry - 26), (rx + 60, y), (x - 80, y)] if y < ry else [(rx + 140, ry), (x - 80, y)], CINZA, a, 4)
    # passo 3: à noite, IR ligado, ler o visor (sem valor)
    l3 = ap(t, m["p3"], 0.4)
    ic_lua(d, 1700, 280, AMBAR, ap(t, m["noite"], 0.4), 0.9)
    ir = ap(t, m["ir"], 0.4)
    ic_camera(d, 1520, 270, BRANCO, ir, 0.7, led=VERMELHO)
    for i in range(3):
        d.circ(1440 - i * 4, 252 + i * 18, 5, None, ir * (0.4 + 0.6 * ((int(t * 6) + i) % 2)), fill=VERMELHO)
    d.circ(mx, my - 44, 110, VERDE, ler * (0.4 + 0.6 * pulso), 5)
    d.txt(mx, my - 190, "LEIA AQUI, EM WATTS", 30, VERDE, ler, "Bold")
    # passo 4: calculadora do fabricante
    p4 = ap(t, m["p4"], 0.4) * (1 - ap(t, m["folga"] - 0.2, 0.4))
    ic_calculadora(d, 1180, 400, BRANCO, p4, 1.0)
    d.fluxo((mx + 70, my - 60), (1120, 410), t, VERDE, p4)
    d.txt(1180, 296, "CALCULADORA DO FABRICANTE", 28, VERDE, p4, "SemiBold")
    # folga: régua de 0 a 300 W, sem valor medido
    fo = ap(t, m["folga"], 0.5)
    if fo > 0.01:
        bx0, bx1, by = 520, 1500, 960
        d.rr([bx0, by - 26, bx1, by + 26], 26, CINZA, fo, 4)
        d.rr([bx0 + 6, by - 20, bx0 + (bx1 - bx0) * 0.42, by + 20], 20, None, fo, fill=VERDE)
        d.txt(bx0 + 20, by - 56, "SEU CONSUMO", 26, VERDE, fo, "SemiBold", "lm")
        d.line([(bx1, by - 44), (bx1, by + 44)], VERMELHO, fo, 6)
        d.txt(bx1, by + 70, "300 W", 30, VERMELHO, fo)
        f2 = ap(t, m["folga"] + 0.6, 0.4)
        x1 = bx0 + (bx1 - bx0) * 0.42
        d.line([(x1 + 14, by + 36), (x1 + 14, by + 52), (bx1 - 14, by + 52), (bx1 - 14, by + 36)], VERDE, f2, 5)
        d.txt((x1 + bx1) / 2, by + 86, "FOLGA", 34, VERDE, f2)


CENAS = {"apagao": cena_apagao, "sistema_apaga": cena_sistema_apaga, "corrente": cena_corrente, "va": cena_va,
         "modos": cena_modos, "autonomia": cena_autonomia, "medir": cena_medir}


# ------------------------------------------------------------------ cenas verticais (Shorts 1080x1920)
INF = 1e9


def cena_v_apaga(d: D, t, m, c):
    """Short: gravador, fonte das câmeras (e as câmeras) e roteador apagam; sem gravar e sem celular."""
    g, f, r, res = m.get("gravador", INF), m.get("fonte", INF), m.get("roteador", INF), m.get("resultado", INF)
    itens = [("camera", "Câmeras", 290, 760, f), ("gravador", "Gravador", 790, 760, g),
             ("switch", "Fonte / switch", 290, 1010, f), ("roteador", "Roteador", 790, 1010, r)]
    for nome, rot, x, y, off in itens:
        lig = 1 - ap(t, off + 0.15, 0.35)
        no(d, nome, x, y, lig, 1.0, 1.25, rot.upper(), dy_rot=122)
        d.xis(x + 120, y - 30, 20, VERMELHO, ap(t, off + 0.35, 0.3), 8)
    a = ap(t, res, 0.4)
    d.txt(540, 1240, "SEM GRAVAR · SEM CELULAR", 54, VERMELHO, a)


def cena_v_roteador(d: D, t, m, c):
    """Short: falta luz, o nobreak segura câmeras e gravador, o roteador está direto na tomada e cai;
    a gravação segue no HD, mas o celular fica sem imagem. Corrigido: roteador também no nobreak."""
    cai, cons = m.get("cai", INF), m.get("conserta", INF)
    sem_luz = ap(t, cai, 0.3)
    ok = ap(t, cons, 0.6)
    rot_on = max(1 - sem_luz, ok)
    yl, yp = 950, 1200
    xc, xg, xr = 175, 455, 830
    # celular em cima do roteador
    cel = mix(TELA, (30, 110, 90), rot_on)
    no(d, "celular", xr, 690, rot_on, 1.0, 1.05, "CELULAR", dy_rot=-100, tela=cel)
    if rot_on > 0.5:
        for i in range(4):
            x0 = xr - 24 + (i % 2) * 25
            y0 = 690 - 48 + (i // 2) * 30
            d.rr([x0, y0, x0 + 22, y0 + 26], 2, None, rot_on, fill=(60, 160, 120))
    d.xis(xr, 685, 22, VERMELHO, ap(t, m.get("celular", cai + 0.6), 0.3) * (1 - ok), 8)
    d.fluxo((xr, yl - 50), (xr, 690 + 80), t, VERDE, 1.0, ativo=rot_on > 0.5, vel=90)
    # linha câmera - gravador - roteador
    d.elos(xc + 75, xg - 98, yl, VERDE, 1.0)
    d.elos(xg + 98, xr - 88, yl, mix(APAGADO, VERDE, rot_on), 1.0)
    no(d, "camera", xc, yl, 1.0, 1.0, 1.0, "CÂMERAS", dy_rot=-100)
    no(d, "gravador", xg, yl, 1.0, 1.0, 1.1, "GRAVADOR", dy_rot=-100)
    no(d, "roteador", xr, yl, rot_on, 1.0, 1.1, "ROTEADOR", dy_rot=-110)
    # gravando no HD
    gv = ap(t, m.get("gravando", cai + 0.5), 0.3)
    blink = VERMELHO if int(t * 2) % 2 == 0 else (120, 40, 36)
    d.circ(xg - 70, yl + 62, 9, None, gv, fill=blink)
    d.txt(xg - 52, yl + 62, "GRAVANDO", 26, BRANCO, gv, "SemiBold", "lm")
    hd = ap(t, m.get("hd", INF), 0.4)
    d.circ(xg, yl, 120, VERDE, hd * (0.5 + 0.5 * math.sin(t * 5)), 6)
    d.txt(xg, yl + 150, "NO HD", 34, VERDE, hd)
    # energia: nobreak alimenta câmeras e gravador (e o roteador, depois da correção)
    xn = 315
    no(d, "nobreak", xn, yp, 1.0, 1.0, 0.85, "", halo=True)
    d.txt(xn + 64, yp + 40, "NOBREAK", 30, VERDE, 1.0, "SemiBold", "lm")
    bus = yl + 110
    d.fluxo((xn, yp - 72), (xn, bus), t, VERDE, 1.0)
    d.fluxo((xn, bus), (xc, bus), t, VERDE, 1.0)
    d.fluxo((xn, bus), (xg, bus), t, VERDE, 1.0)
    d.fluxo((xc, bus), (xc, yl + 66), t, VERDE, 1.0)
    d.fluxo((xg, bus), (xg, yl + 36), t, VERDE, 1.0)
    if ok > 0.01:
        d.fluxo((xg, bus), (xr, bus), t, VERDE, ok)
        d.fluxo((xr, bus), (xr, yl + 42), t, VERDE, ok)
    # roteador direto na tomada (antes da correção)
    tom = 1 - ok
    ic_tomada(d, xr, yp + 10, mix(APAGADO, BRANCO, 1 - sem_luz), tom, 0.75)
    d.xis(xr, yp + 10, 40, VERMELHO, tom * sem_luz, 9)
    d.fluxo((xr, yp - 42), (xr, yl + 42), t, VERDE, tom, ativo=sem_luz < 0.5)
    to = ap(t, m.get("tomada", INF), 0.4) * tom
    d.circ(xr, yp + 10, 78, VERMELHO, to * (0.5 + 0.5 * math.sin(t * 5)), 6)
    d.txt(xr, yp + 92, "DIRETO NA TOMADA", 28, VERMELHO, to, "Bold")
    d.check(xr + 90, yl - 70, 22, VERDE, ok, 8)


CENAS.update({"v_apaga": cena_v_apaga, "v_roteador": cena_v_roteador})
