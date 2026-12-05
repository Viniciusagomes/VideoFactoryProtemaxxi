"""Cenas reais nos Shorts (1080x1920): foto grande do produto, take pronto ou animação 2D vertical.

Usado pela fabrica.py quando uma cena do roteiro tem "real" em vez de cenário com personagens:
    "cenas": {"foto_frente": {"real": {"tipo": "foto", "foto": "06-frente.jpeg", "zoom": [1.1, 1.2], "foco": [360, 700]}},
              "take": {"real": {"tipo": "take", "arquivo": "saida/.../clipe.mp4", "trecho": [0, 6], "centro": [1250, 620],
                                "selo": "SIMULAÇÃO"}},
              "anim": {"real": {"tipo": "anim", "cena": "v_apaga", "fundo": "06-frente.jpeg"}}}
Cada fala pode ter "tela" (sobretítulo verde, título branco + verde, número grande, linha de apoio e selo) e,
nas animações, "marcas": trecho da fala (ou segundos desde o início dela) em que cada passo do desenho acontece.
Linguagem do carrossel "Vai viajar?": foto real grande, verde da marca sobre verde-petróleo, logo CFTV Clube.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import longo_anim as LA
from longo import BAHN, BRANCO, LOGO, PETROLEO, VERDE, VERMELHO, bahn, gradacao  # noqa: F401
from video import FFMPEG, FPS, LARG, ALT, suave, texto_quebrado

RAIZ = Path(__file__).resolve().parents[1]


def _gradiente(y0, y1, a0, a1) -> Image.Image:
    a = np.zeros((ALT, LARG, 4), np.uint8)
    a[..., :3] = PETROLEO
    ys = np.arange(ALT, dtype=np.float32)
    p = np.clip((ys - y0) / (y1 - y0), 0, 1)
    al = (a0 + (a1 - a0) * p) * ((ys >= min(y0, y1) - 1e9))
    a[..., 3] = np.tile((np.clip(al, 0, 1) * 255).astype(np.uint8)[:, None], (1, LARG))
    return Image.fromarray(a, "RGBA")


class Real:
    def __init__(self, produto: str, cache: Path):
        self.fotos = RAIZ / "produtos" / produto / "fotos" if produto else None
        self.cache = cache
        self._c: dict = {}
        # sombra em cima (texto) e embaixo (legenda), sem divisórias
        topo = _gradiente(0, 1000, 0.96, 0.0)
        base = _gradiente(1080, 1920, 0.0, 0.92)
        topo.alpha_composite(base)
        self.sombra = topo
        lg = Image.open(LOGO).convert("RGBA")
        self.logo = lg.resize((round(lg.width * 0.85), round(lg.height * 0.85)))

    # ------------------------------------------------------------ material
    def foto(self, nome: str) -> Image.Image:
        k = ("foto", nome)
        if k not in self._c:
            self._c[k] = gradacao(Image.open(self.fotos / nome))
        return self._c[k]

    def fundo_desfocado(self, nome: str) -> Image.Image:
        k = ("fundo", nome)
        if k not in self._c:
            im = self.foto(nome)
            esc = max(LARG / im.width, ALT / im.height) * 1.08
            im = im.resize((round(im.width * esc), round(im.height * esc)))
            x0, y0 = (im.width - LARG) // 2, (im.height - ALT) // 2
            im = im.crop((x0, y0, x0 + LARG, y0 + ALT)).filter(ImageFilter.GaussianBlur(40))
            self._c[k] = Image.blend(im, Image.new("RGB", (LARG, ALT), PETROLEO), 0.62).convert("RGBA")
        return self._c[k]

    def quadros_take(self, arquivo: str) -> list[Path]:
        origem = RAIZ / arquivo
        pasta = self.cache / ("take-" + origem.stem)
        if not pasta.exists() or not any(pasta.glob("*.png")):
            pasta.mkdir(parents=True, exist_ok=True)
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(origem), "-vf", f"fps={FPS}", str(pasta / "%05d.png")], check=True)
        return sorted(pasta.glob("*.png"))

    # ------------------------------------------------------------ cenas
    def cena_foto(self, r: dict, p: float) -> Image.Image:
        im = self.foto(r["foto"])
        z = r["zoom"][0] + (r["zoom"][1] - r["zoom"][0]) * suave(p)
        esc = max(LARG / im.width, ALT / im.height) * z
        fw, fh = round(im.width * esc), round(im.height * esc)
        fx, fy = r.get("foco", [im.width / 2, im.height / 2])
        cx, cy = r.get("alvo", [LARG / 2, ALT * 0.53])
        x0 = min(max(fx * esc - cx, 0), fw - LARG)
        y0 = min(max(fy * esc - cy, 0), fh - ALT)
        bw, bh = LARG / esc, ALT / esc
        bx, by = min(max(x0 / esc, 0), im.width - bw), min(max(y0 / esc, 0), im.height - bh)
        out = im.resize((LARG, ALT), Image.BICUBIC, box=(bx, by, bx + bw, by + bh))
        return out.convert("RGBA")

    def cena_take(self, r: dict, tl: float) -> Image.Image:
        qs = self._c.setdefault(("take", r["arquivo"]), self.quadros_take(r["arquivo"]))
        a, b = r.get("trecho", [0, len(qs) / FPS])
        tt = min(a + tl, b)
        fr = Image.open(qs[min(int(tt * FPS), len(qs) - 1)]).convert("RGB")
        # fundo: o próprio take ampliado e desfocado
        esc = ALT / fr.height
        bg = fr.resize((round(fr.width * esc), ALT))
        cx = r.get("centro", [fr.width / 2, fr.height / 2])[0] * esc
        x0 = int(min(max(cx - LARG / 2, 0), bg.width - LARG))
        bg = bg.crop((x0, 0, x0 + LARG, ALT)).filter(ImageFilter.GaussianBlur(30))
        bg = Image.blend(bg, Image.new("RGB", (LARG, ALT), PETROLEO), 0.55).convert("RGBA")
        # recorte grande do take, centrado no ponto de interesse
        w, h = r.get("recorte", [900, 1080])
        cx, cy = r.get("centro", [fr.width / 2, fr.height / 2])
        rx0 = min(max(cx - w / 2, 0), fr.width - w)
        ry0 = min(max(cy - h / 2, 0), fr.height - h)
        alt = round(LARG * h / w)
        fg = fr.resize((LARG, alt), Image.BICUBIC, box=(rx0, ry0, rx0 + w, ry0 + h)).convert("RGBA")
        bg.alpha_composite(fg, (0, (ALT - alt) // 2 + 40))
        return bg

    def cena_anim(self, r: dict, t: float, m: dict) -> Image.Image:
        k = ("fundo_anim", r.get("fundo", ""))
        if k not in self._c:
            base = self.fundo_desfocado(r["fundo"]).copy() if r.get("fundo") else Image.new("RGBA", (LARG, ALT), PETROLEO + (255,))
            base.alpha_composite(Image.new("RGBA", (LARG, ALT), PETROLEO + (120,)))
            self._c[k] = base.convert("RGB").resize((LARG * LA.S, ALT * LA.S), Image.BILINEAR)
        big = self._c[k].copy()
        d = LA.D(big, bahn)
        LA.CENAS[r["cena"]](d, t, m, {"anim": {"_de": 0}})
        return big.reduce(LA.S).convert("RGBA")

    def quadro(self, r: dict, t: float, ini: float, fim: float, marcas: dict) -> Image.Image:
        tl = t - ini
        if r["tipo"] == "foto":
            im = self.cena_foto(r, tl / max(fim - ini, 0.1))
        elif r["tipo"] == "take":
            im = self.cena_take(r, tl)
        else:
            im = self.cena_anim(r, t, marcas)
        im.alpha_composite(self.sombra)
        im.alpha_composite(self.logo, (54, 46))
        if r.get("selo"):
            self.selo(im, r["selo"], VERMELHO if r["selo"].startswith("SIMULA") else VERDE, cheio=r["selo"].startswith("SIMULA"))
        return im

    # ------------------------------------------------------------ texto
    def selo(self, im: Image.Image, txt: str, cor, cheio: bool = False):
        d = ImageDraw.Draw(im)
        f = bahn(34, "SemiBold")
        w = f.getlength(txt)
        x1, y0 = LARG - 54, 62
        x0 = x1 - w - 56
        if cheio:
            d.rounded_rectangle([x0, y0, x1, y0 + 64], 32, fill=cor)
            d.text((x0 + 28, y0 + 13), txt, font=f, fill=BRANCO)
        else:
            d.rounded_rectangle([x0, y0, x1, y0 + 64], 32, outline=cor, width=4)
            d.text((x0 + 28, y0 + 13), txt, font=f, fill=cor)

    def tela(self, im: Image.Image, it: dict, a: float, y0: int = 250):
        """Bloco de texto do carrossel: sobretítulo verde, título branco + verde, número grande, apoio."""
        if a <= 0.01:
            return
        camada = Image.new("RGBA", (LARG, ALT), (0, 0, 0, 0))
        d = ImageDraw.Draw(camada)
        x, y = 70, y0 + round((1 - a) * 24)
        if it.get("kicker"):
            for ln in texto_quebrado(it["kicker"], bahn(40, "SemiBold"), LARG - 140):
                d.text((x, y), ln, font=bahn(40, "SemiBold"), fill=VERDE, stroke_width=4, stroke_fill=PETROLEO)
                y += 52
            y += 8
        if it.get("grande"):
            d.text((x - 6, y), it["grande"], font=bahn(230), fill=VERDE, stroke_width=6, stroke_fill=PETROLEO)
            y += 240
        tit = it.get("titulo", [])
        f = bahn(108 if all(len(s) <= 14 for s in tit) else 92)
        for i, s in enumerate(tit):
            for ln in texto_quebrado(s, f, LARG - 140):
                d.text((x, y), ln, font=f, fill=BRANCO if i == 0 else VERDE, stroke_width=5, stroke_fill=PETROLEO)
                y += f.size + 6
        if it.get("sub"):
            y += 14
            for ln in texto_quebrado(it["sub"], bahn(48, "SemiBold"), LARG - 140):
                d.text((x, y), ln, font=bahn(48, "SemiBold"), fill=BRANCO, stroke_width=4, stroke_fill=PETROLEO)
                y += 60
        if it.get("selo"):
            self.selo(camada, it["selo"], VERDE)
        camada.putalpha(camada.getchannel("A").point(lambda v: round(v * a)))
        im.alpha_composite(camada)
