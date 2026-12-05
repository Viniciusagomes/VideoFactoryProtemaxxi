"""Vídeos longos horizontais (16:9) na linguagem do carrossel "Vai viajar?".

Separado do motor dos Shorts (video.py/fabrica.py continuam 1080x1920 e não mudam).

Linguagem: foto real grande em tela com luz cinematográfica, verde da marca sobre verde-petróleo escuro,
texto curto sobre a cena (sobretítulo verde, título branco + verde, linha de apoio), logo CFTV Clube.
Sem divisórias, sem cards, sem imagens miúdas.

Uso:
    python ferramentas/longo.py <slug>                       # saida/<slug>/corte-base-v<N>.mp4 (longa inteira)
    python ferramentas/longo.py <slug> --trecho 0,29         # só esse trecho: saida/<slug>/amostra-v<N>-0-29.mp4
    python ferramentas/longo.py <slug> --quadros 5,30        # só os quadros desses segundos (PNG)
    python ferramentas/longo.py <slug> --texto               # só roteiro.md e timeline.png
    python ferramentas/longo.py <slug> --audio audio-v3      # longa inteira + narração de saida/<slug>/audio-v3/<id>.mp3
    --debug                                                  # régua de tempo e status por cima (revisão)

Roteiro: videos/<slug>/roteiro.json. Categorias de clipe:
  fotos-reais  -> planos com foto, foco, zoom e alvo na tela (movimento de câmera sobre a foto real)
  grafico      -> igual, com a foto mais escura e o texto como protagonista
  chatgpt      -> take do ChatGPT em saida/<slug>/clipes/<arquivo>; selo fixo (SIMULAÇÃO ou ILUSTRAÇÃO)
  take-bancada -> espaço marcado até o take ser filmado
  animacao     -> diagrama 2D próprio desenhado em código (ferramentas/longo_anim.py)
Qualquer clipe pode ter "anim" (diagrama a partir de "de"); marcas, "de" e os tempos da tela aceitam um trecho
da narração no lugar do segundo: vira o instante em que a voz diz aquilo (áudio de "audio_sync" no roteiro).
Clipes ainda sem material viram espaço marcado (sobre a cena escura, sem divisórias).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from video import FFMPEG, fonte, suave, texto_quebrado  # noqa: E402
import longo_anim  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
W, H, FPS = 1920, 1080, 30
CHARS_POR_S = 16.0  # ritmo medido da voz clonada do Vinícius nos Shorts 19, 21 e 30

VERDE = (0, 216, 132)       # verde do carrossel
PETROLEO = (5, 25, 27)      # fundo do carrossel
BRANCO = (250, 248, 242)
VERMELHO = (226, 59, 48)
LOGO = RAIZ / "assets" / "marca" / "cftvclube-logo-branco.png"
BAHN = "C:/Windows/Fonts/bahnschrift.ttf"

COR_CAT = {"take-bancada": (242, 140, 40), "chatgpt": (124, 77, 190), "grafico": (43, 123, 185), "fotos-reais": (31, 174, 90),
           "animacao": (0, 170, 160), "video-real": (200, 60, 60)}
NOME_CAT = {"take-bancada": "TAKE DE BANCADA", "chatgpt": "TAKE DO CHATGPT", "grafico": "GRÁFICO DO MOTOR", "fotos-reais": "FOTOS REAIS",
            "animacao": "ANIMAÇÃO 2D", "video-real": "VÍDEO REAL"}

_FONTES: dict = {}


def bahn(tam: int, peso: str = "Bold") -> ImageFont.FreeTypeFont:
    k = (tam, peso)
    if k not in _FONTES:
        if Path(BAHN).exists():
            f = ImageFont.truetype(BAHN, tam)
            f.set_variation_by_name(peso)
        else:
            f = fonte(tam)
        _FONTES[k] = f
    return _FONTES[k]


def tc(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


def limpar(txt: str) -> str:
    return re.sub(r"\[(?![A-Z_0-9]+\])[^\]]*\]\s*", "", txt).strip()


def seg_narracao(c: dict) -> float:
    return sum(len(limpar(n["texto"])) for n in c.get("narracao", [])) / CHARS_POR_S


def lerp(a, b, p):
    return a + (b - a) * p


# ------------------------------------------------------------------ luz e cor
def gradacao(im: Image.Image) -> Image.Image:
    """Grade cinematográfica: contraste, sombras para o verde-petróleo, altas levemente quentes."""
    x = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    lum = x.mean(axis=2, keepdims=True)
    x = np.clip((x - 0.5) * 1.18 + 0.47, 0, 1) ** 1.15
    sombra = np.array(PETROLEO, np.float32) / 255
    x = x * (1 - 0.45 * (1 - lum)) + sombra * 0.45 * (1 - lum)
    x = x + (lum ** 3) * np.array([0.05, 0.025, -0.02], np.float32)
    return Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))


def mascara_borda(w: int, h: int, fx: float = 0.16, fy: float = 0.10) -> Image.Image:
    """Alfa com bordas esfumadas: a foto se dissolve na cena, sem divisória."""
    xs = np.minimum(np.arange(w) / (w * fx), (w - 1 - np.arange(w)) / (w * fx)).clip(0, 1)
    ys = np.minimum(np.arange(h) / (h * fy), (h - 1 - np.arange(h)) / (h * fy)).clip(0, 1)
    m = np.outer(suave_np(ys), suave_np(xs))
    return Image.fromarray((m * 255).astype(np.uint8), "L")


def suave_np(x):
    return x * x * (3 - 2 * x)


def camada_luz(cx: float, cy: float, texto_esq: bool) -> Image.Image:
    """Vinheta com luz de recorte no produto + sombra verde-petróleo à esquerda para o texto."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx) / (W * 0.42)) ** 2 + ((yy - cy) / (H * 0.62)) ** 2)
    escuro = np.clip((d - 0.35) / 0.9, 0, 1) ** 1.3 * 0.85
    if texto_esq:
        esq = np.clip(1 - xx / (W * 0.62), 0, 1) ** 1.4 * 0.88
        escuro = np.maximum(escuro, esq)
    a = np.zeros((H, W, 4), np.uint8)
    a[..., :3] = PETROLEO
    a[..., 3] = (np.clip(escuro, 0, 0.94) * 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def faixa_luz() -> Image.Image:
    """Feixe diagonal suave que atravessa a cena uma vez por plano (brilho de vitrine)."""
    w = 900
    xx = np.arange(w, dtype=np.float32)
    perfil = np.exp(-((xx - w / 2) / (w * 0.18)) ** 2) * 0.10
    a = np.zeros((H, w, 4), np.uint8)
    a[..., :3] = (255, 236, 205)
    a[..., 3] = (np.tile(perfil, (H, 1)) * 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA").rotate(-14, expand=True, resample=Image.BICUBIC)


class Projeto:
    def __init__(self, slug: str, debug: bool = False):
        self.slug = slug
        self.debug = debug
        self.pasta = RAIZ / "videos" / slug
        self.r = json.loads((self.pasta / "roteiro.json").read_text(encoding="utf-8"))
        self.versao = self.r.get("versao", 1)
        self.fotos = RAIZ / "produtos" / self.r["produto"] / "fotos"
        self.saida = RAIZ / "saida" / slug
        self.saida.mkdir(parents=True, exist_ok=True)
        t = 0.0
        caps = {c["ini"]: c["titulo"] for c in self.r["capitulos"]}
        cap = ""
        for c in self.r["clipes"]:
            cap = caps.get(c["id"], cap)
            c["_ini"], c["_cap"] = t, cap
            t += c["dur"]
        self.total = t
        self._cache: dict = {}
        self.logo = Image.open(LOGO).convert("RGBA") if LOGO.exists() else None
        self.sincronizar()

    # ------------------------------------------------------------ sincronia com a narração
    def trechos_fala(self, c: dict) -> tuple[list, float] | None:
        """Trechos com voz (início, fim) do áudio do clipe, pelo silencedetect."""
        pasta = self.saida / self.r.get("audio_sync", "")
        arq = next((pasta / f"{c['id']}{e}" for e in (".wav", ".mp3") if (pasta / f"{c['id']}{e}").exists()), None)
        if not self.r.get("audio_sync") or arq is None:
            return None
        out = subprocess.run([FFMPEG, "-hide_banner", "-i", str(arq), "-af", "silencedetect=noise=-42dB:d=0.25", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
        total = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3])
        ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
        fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
        fala, t = [], 0.0
        for a, b in zip(ini, fim + [total] * (len(ini) - len(fim))):
            if a > t + 0.05:
                fala.append((t, a))
            t = b
        if total > t + 0.05:
            fala.append((t, total))
        return fala, total

    def t_frase(self, c: dict, frase: str) -> float:
        """Segundo do clipe em que a voz diz a frase: posição no texto distribuída só sobre os trechos com voz."""
        txt = " ".join(limpar(n["texto"]) for n in c.get("narracao", []))
        i = txt.lower().find(frase.lower())
        if i < 0:
            raise SystemExit(f"{c['id']}: trecho não encontrado na narração: {frase!r}")
        k = ("fala", c["id"])
        if k not in self._cache:
            self._cache[k] = self.trechos_fala(c)
        tf = self._cache[k]
        ent = c.get("entrada", 0.6)
        if not tf:
            return ent + i / CHARS_POR_S
        fala, _ = tf
        alvo = i / len(txt) * sum(b - a for a, b in fala)
        for a, b in fala:
            if alvo <= b - a:
                # no começo de uma frase, encosta no início da fala (depois da pausa)
                return ent + (a if alvo < 0.45 else a + alvo)
            alvo -= b - a
        return ent + fala[-1][1]

    def sincronizar(self):
        for c in self.r["clipes"]:
            res = lambda v, c=c, d=0.0: v if isinstance(v, (int, float)) else max(self.t_frase(c, v) + d, 0.0)
            if c.get("anim"):
                a = c["anim"]
                a["_de"] = res(a.get("de", 0))
                a["_m"] = {k: res(v) for k, v in a.get("marcas", {}).items()}
            for it in c.get("tela", []):
                it["de"] = round(res(it["de"], d=-0.15), 2)
                it["ate"] = round(min(res(it["ate"], d=-0.1), c["dur"]), 2)

    # ------------------------------------------------------------ cache de imagens
    def foto(self, nome: str) -> Image.Image:
        k = ("foto", nome)
        if k not in self._cache:
            self._cache[k] = gradacao(Image.open(self.fotos / nome))
        return self._cache[k]

    def fundo(self, nome: str) -> Image.Image:
        k = ("fundo", nome)
        if k not in self._cache:
            im = self.foto(nome)
            esc = max(W / im.width, H / im.height) * 1.1
            im = im.resize((round(im.width * esc), round(im.height * esc)))
            im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
            im = im.filter(ImageFilter.GaussianBlur(45))
            self._cache[k] = Image.blend(im, Image.new("RGB", (W, H), PETROLEO), 0.6).convert("RGBA")
        return self._cache[k]

    def mascara(self, nome: str) -> Image.Image:
        k = ("mask", nome)
        if k not in self._cache:
            im = self.foto(nome)
            self._cache[k] = mascara_borda(im.width, im.height)
        return self._cache[k]

    def luz(self, cx: int, cy: int, esq: bool) -> Image.Image:
        k = ("luz", cx // 40, cy // 40, esq)
        if k not in self._cache:
            self._cache[k] = camada_luz(cx, cy, esq)
        return self._cache[k]

    # ------------------------------------------------------------ cena (foto real em movimento)
    def cena(self, pl: dict, p: float, esq: bool) -> Image.Image:
        nome = pl["foto"]
        im, m = self.foto(nome), self.mascara(nome)
        z = lerp(pl["zoom"][0], pl["zoom"][1], suave(p))
        a0, a1 = pl["alvo"]
        ax, ay = lerp(a0[0], a1[0], suave(p)), lerp(a0[1], a1[1], suave(p))
        esc = H * z / im.height
        fw, fh = round(im.width * esc), round(im.height * esc)
        fx, fy = round(ax - pl["foco"][0] * esc), round(ay - pl["foco"][1] * esc)
        base = self.fundo(nome).copy()
        fg = im.resize((fw, fh), Image.BILINEAR).convert("RGBA")
        fg.putalpha(m.resize((fw, fh), Image.BILINEAR))
        # recorta o que cai fora da tela antes de compor
        x0, y0 = max(fx, 0), max(fy, 0)
        x1, y1 = min(fx + fw, W), min(fy + fh, H)
        if x1 > x0 and y1 > y0:
            base.alpha_composite(fg.crop((x0 - fx, y0 - fy, x1 - fx, y1 - fy)), (x0, y0))
        base.alpha_composite(self.luz(round(ax), round(ay), esq))
        if pl.get("escuro"):
            base.alpha_composite(Image.new("RGBA", (W, H), PETROLEO + (round(255 * pl["escuro"]),)))
        fx_luz = self._cache.setdefault("faixa", faixa_luz())
        xl = round(lerp(-fx_luz.width, W, p))
        base.alpha_composite(fx_luz, (xl, (H - fx_luz.height) // 2))
        return base

    def plano_em(self, c: dict, t: float):
        acc = 0.0
        for pl in c["planos"]:
            if t < acc + pl["dur"] or pl is c["planos"][-1]:
                return pl, min((t - acc) / pl["dur"], 1.0)
            acc += pl["dur"]

    # ------------------------------------------------------------ take pronto (ChatGPT)
    def quadros_arquivo(self, c: dict) -> list[Path]:
        pasta = self.saida / "cache" / c["id"]
        origem = self.saida / "clipes" / c["arquivo"]
        if not origem.exists():
            return []
        marca = pasta / ".origem"
        assinatura = f"{origem.name}:{origem.stat().st_size}:{origem.stat().st_mtime_ns}"
        if not marca.exists() or marca.read_text() != assinatura:
            pasta.mkdir(parents=True, exist_ok=True)
            for q in pasta.glob("*.png"):
                q.unlink()
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(origem), "-vf",
                            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                            str(pasta / "%05d.png")], check=True)
            marca.write_text(assinatura)
        return sorted(pasta.glob("*.png"))

    def espaco(self, c: dict) -> Image.Image:
        """Espaço marcado de um take que ainda não chegou: cena escura, texto sobre ela."""
        k = ("espaco", c["id"])
        if k not in self._cache:
            base = self.fundo("06-frente.jpeg").copy()
            base.alpha_composite(Image.new("RGBA", (W, H), PETROLEO + (200,)))
            d = ImageDraw.Draw(base)
            cor = COR_CAT[c["categoria"]]
            d.text((110, 300), f"FALTA · {NOME_CAT[c['categoria']]} · {c['id']}", font=bahn(34, "SemiBold"), fill=cor)
            y = 350
            for ln in texto_quebrado(c["titulo"], bahn(84), 1500):
                d.text((110, y), ln, font=bahn(84), fill=BRANCO)
                y += 96
            y += 20
            for ln in texto_quebrado(c["enquadramento"], bahn(32, "Regular"), 1450)[:5]:
                d.text((110, y), ln, font=bahn(32, "Regular"), fill=(200, 210, 205))
                y += 42
            self._cache[k] = base
        return self._cache[k].copy()

    # ------------------------------------------------------------ texto sobre a cena
    def texto(self, im: Image.Image, it: dict, t: float):
        a = suave((t - it["de"]) / 0.6) * (1 - suave((t - (it["ate"] - 0.45)) / 0.45))
        if a <= 0.01:
            return
        camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(camada)
        x = 110
        if it.get("pos") == "topo":  # diagrama na cena: texto compacto embaixo do logo
            sobe = round((1 - suave((t - it["de"]) / 0.6)) * 18)
            y = 196 + sobe
            if it.get("kicker"):
                d.text((x, y), it["kicker"], font=bahn(30, "SemiBold"), fill=VERDE)
                y += 46
            xx = x
            for i, s in enumerate(it.get("titulo", [])):
                f = bahn(66)
                d.text((xx, y), s, font=f, fill=BRANCO if i == 0 else VERDE)
                xx += f.getlength(s + " ")
            if it.get("selo"):
                self.selo(d, it["selo"], VERDE, contorno=True)
            camada.putalpha(camada.getchannel("A").point(lambda v: round(v * a)))
            im.alpha_composite(camada)
            return
        sobe = round((1 - suave((t - it["de"]) / 0.6)) * 28)
        tit = it.get("titulo", [])
        f_tit = bahn(104 if all(len(s) <= 16 for s in tit) else 82)
        linhas = []  # (texto, fonte, cor, espaço depois)
        if it.get("kicker"):
            linhas.append((it["kicker"], bahn(30, "SemiBold"), VERDE, 26))
        if it.get("grande"):
            linhas.append((it["grande"], bahn(200), VERDE, 6))
        for i, s in enumerate(tit):
            for ln in texto_quebrado(s, f_tit, 820):
                linhas.append((ln, f_tit, BRANCO if i == 0 else VERDE, 6))
        if it.get("sub"):
            linhas.append(("", bahn(10), BRANCO, 18))
            for ln in texto_quebrado(it["sub"], bahn(40, "SemiBold"), 800):
                linhas.append((ln, bahn(40, "SemiBold"), BRANCO, 10))
        alt = sum(f.size + e for _, f, _, e in linhas)
        y = (H - alt) // 2 + 30 + sobe
        for s, f, cor, e in linhas:
            if s:
                d.text((x, y), s, font=f, fill=cor)
            y += f.size + e
        if it.get("selo"):
            self.selo(d, it["selo"], VERDE, contorno=True)
        camada.putalpha(camada.getchannel("A").point(lambda v: round(v * a)))
        im.alpha_composite(camada)

    def selo(self, d: ImageDraw.ImageDraw, txt: str, cor, contorno: bool):
        f = bahn(28, "SemiBold")
        w = f.getlength(txt)
        x1, y0 = W - 70, 64
        x0 = x1 - w - 48
        if contorno:
            d.rounded_rectangle([x0, y0, x1, y0 + 54], 27, outline=cor, width=3)
            d.text((x0 + 24, y0 + 11), txt, font=f, fill=cor)
        else:
            d.rounded_rectangle([x0, y0, x1, y0 + 54], 27, fill=cor)
            d.text((x0 + 24, y0 + 11), txt, font=f, fill=BRANCO)

    def marca(self, im: Image.Image):
        if self.logo:
            lg = self._cache.setdefault("logo", self.logo.resize((round(self.logo.width * 0.95), round(self.logo.height * 0.95))))
            im.alpha_composite(lg, (100, 52))

    # ------------------------------------------------------------ quadro
    def clipe_em(self, tg: float) -> tuple[dict, float]:
        for c in self.r["clipes"]:
            if tg < c["_ini"] + c["dur"]:
                return c, tg - c["_ini"]
        c = self.r["clipes"][-1]
        return c, c["dur"] - 1e-3

    def enquadrar(self, im: Image.Image, c: dict, t: float) -> Image.Image:
        """Push-in no take pronto (escala ao redor de uma âncora), p.ex. para tirar um selo gravado do quadro."""
        e = c.get("enquadrar")
        if not e:
            return im
        s = lerp(e["escala"][0], e["escala"][1], suave(t / c.get("arquivo_dur", c["dur"])))
        ax, ay = e["ancora"]
        im = im.resize((round(W * s), round(H * s)), Image.BICUBIC)
        x0, y0 = round(ax * s - ax), round(ay * s - ay)
        return im.crop((x0, y0, x0 + W, y0 + H))

    def quadro(self, tg: float) -> Image.Image:
        c, t = self.clipe_em(tg)
        im = None
        no_take = False
        fotos = [p for p in c.get("planos", []) if "foto" in p]
        an = c.get("anim")
        if an and t >= an["_de"]:
            im = self.animacao(c, t)
        elif c.get("arquivo") and c.get("segmentos"):
            qs = self._cache.setdefault(("arq", c["id"]), self.quadros_arquivo(c))
            if qs:  # recortes do mesmo take (fração da duração do clipe; trecho do take; push-in próprio)
                no_take = True
                acc, seg, p = 0.0, c["segmentos"][-1], 1.0
                for sg in c["segmentos"]:
                    if t < (acc + sg["dur"]) * c["dur"]:
                        seg, p = sg, (t - acc * c["dur"]) / (sg["dur"] * c["dur"])
                        break
                    acc += sg["dur"]
                tt = lerp(seg["take"][0], seg["take"][1], p)
                im = Image.open(qs[min(int(tt * FPS), len(qs) - 1)]).convert("RGBA")
                s_ = lerp(seg["escala"][0], seg["escala"][1], suave(p))
                cx, cy = seg["centro"]  # recorte centrado num ponto do take, sem sair da imagem
                cw, ch = W / s_, H / s_
                x0, y0 = min(max(cx - cw / 2, 0), W - cw), min(max(cy - ch / 2, 0), H - ch)
                im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
                if c.get("tela"):
                    im.alpha_composite(self._sombra_texto())
        elif c.get("arquivo"):
            qs = self._cache.setdefault(("arq", c["id"]), self.quadros_arquivo(c))
            dur_arq = c.get("arquivo_dur", c["dur"])
            if qs and (t < dur_arq or not fotos):  # depois do take, segue nos macros das fotos (se houver)
                no_take = True
                im = self.enquadrar(Image.open(qs[min(int(t * FPS), len(qs) - 1)]).convert("RGBA"), c, t)
                if any(it["de"] < dur_arq for it in c.get("tela", [])):
                    im.alpha_composite(self._sombra_texto())  # sombra à esquerda só quando há texto no take
        if im is None and fotos:
            ofs = c.get("arquivo_dur", 0) if c.get("arquivo") else 0
            pl, p = self.plano_em({"planos": fotos}, max(t - ofs, 0))
            im = self.cena(pl, p, any(it.get("pos") == "esq" for it in c.get("tela", [])))
        material = im is not None
        if im is None:
            im = self.espaco(c).convert("RGBA")
        self.marca(im)
        d = ImageDraw.Draw(im)
        if c["categoria"] == "chatgpt" and c.get("selo") and (no_take or not material):
            simul = c["selo"].startswith("SIMULA")
            self.selo(d, c["selo"], VERMELHO if simul else VERDE, contorno=not simul)
        elif c["categoria"] != "chatgpt" and c.get("selo") and material:
            self.selo(d, c["selo"], VERDE, contorno=True)  # p.ex. GUIA: método, não teste
        if material:
            for it in c.get("tela", []):
                self.texto(im, it, t)
        if self.debug:
            self.regua(im, c, t)
        return im.convert("RGB")

    def fundo_anim(self, c: dict) -> Image.Image:
        """Fundo das cenas animadas (2x): a foto do produto desfocada e escura, com luz no centro do diagrama."""
        nome = c["anim"].get("fundo", "06-frente.jpeg")
        k = ("fundo_anim", nome)
        if k not in self._cache:
            base = self.fundo(nome).copy()
            base.alpha_composite(Image.new("RGBA", (W, H), PETROLEO + (150,)))
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((xx - W * 0.55) / (W * 0.55)) ** 2 + ((yy - H * 0.55) / (H * 0.6)) ** 2)
            luz = np.zeros((H, W, 4), np.uint8)
            luz[..., :3] = (20, 70, 66)
            luz[..., 3] = (np.clip(1 - d, 0, 1) ** 1.6 * 120).astype(np.uint8)
            base.alpha_composite(Image.fromarray(luz, "RGBA"))
            base.alpha_composite(self._sombra_texto())
            self._cache[k] = base.convert("RGB").resize((W * longo_anim.S, H * longo_anim.S), Image.BILINEAR)
        return self._cache[k]

    def animacao(self, c: dict, t: float) -> Image.Image:
        a = c["anim"]
        big = self.fundo_anim(c).copy()
        d = longo_anim.D(big, bahn)
        longo_anim.CENAS[a["tipo"]](d, t, a["_m"], c)
        return big.reduce(longo_anim.S).convert("RGBA")

    def _sombra_texto(self) -> Image.Image:
        k = "sombra_texto"
        if k not in self._cache:
            xx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
            a = np.zeros((H, W, 4), np.uint8)
            a[..., :3] = PETROLEO
            yy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
            esq = np.clip(1 - xx / (W * 0.55), 0, 1) ** 1.5 * 0.8
            canto = np.clip(1 - np.sqrt((xx / 520) ** 2 + (yy / 260) ** 2), 0, 1) ** 0.8 * 0.6  # leitura do logo
            a[..., 3] = (np.maximum(esq, canto) * 255).astype(np.uint8)
            self._cache[k] = Image.fromarray(a, "RGBA")
        return self._cache[k]

    def regua(self, im: Image.Image, c: dict, t: float):
        d = ImageDraw.Draw(im, "RGBA")
        tg = c["_ini"] + t
        d.rectangle([0, H - 34, W, H], fill=(0, 0, 0, 200))
        for o in self.r["clipes"]:
            x0, x1 = o["_ini"] / self.total * W, (o["_ini"] + o["dur"]) / self.total * W
            d.rectangle([x0 + 1, H - 26, x1 - 1, H - 8], fill=COR_CAT[o["categoria"]] + (255 if o is c else 110,))
        d.line([(tg / self.total * W, H - 34), (tg / self.total * W, H)], fill=(255, 255, 255), width=4)
        info = f"{c['id']} · {NOME_CAT[c['categoria']]} · {tc(tg)}/{tc(self.total)} · narração ~{seg_narracao(c):.0f}s/{c['dur']}s"
        d.text((20, H - 70), info, font=bahn(24, "SemiBold"), fill=(255, 255, 255))

    # ------------------------------------------------------------ saídas
    def timeline_png(self) -> Path:
        larg, alt = 2400, 190 + 70 * len(self.r["clipes"])
        im = Image.new("RGB", (larg, alt), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.text((30, 20), f"{self.r['titulo']} · v{self.versao} · {tc(self.total)} · 16:9", font=fonte(36), fill=(24, 26, 30))
        x0, x1 = 760, larg - 190
        for k in range(0, int(self.total) + 1, 30):
            x = x0 + k / self.total * (x1 - x0)
            d.line([(x, 80), (x, alt - 70)], fill=(225, 228, 232))
            d.text((x - 20, 75), tc(k), font=fonte(18, "bold"), fill=(120, 126, 134))
        for i, c in enumerate(self.r["clipes"]):
            y = 110 + i * 70
            d.text((30, y + 8), f"{c['id']}  {c['titulo'][:40]}", font=fonte(26, "bold"), fill=(24, 26, 30))
            a = x0 + c["_ini"] / self.total * (x1 - x0)
            b = x0 + (c["_ini"] + c["dur"]) / self.total * (x1 - x0)
            d.rounded_rectangle([a, y, b, y + 50], 8, fill=COR_CAT[c["categoria"]])
            est = seg_narracao(c) / c["dur"] * (b - a)
            d.rectangle([a, y + 40, a + min(est, b - a), y + 50], fill=(24, 26, 30))
            d.text((b + 10, y + 12), f"{tc(c['_ini'])} · {c['dur']} s", font=fonte(20, "bold"), fill=(90, 96, 104))
        y, x = alt - 40, 30
        for cat, cor in COR_CAT.items():
            d.rectangle([x, y, x + 26, y + 26], fill=cor)
            d.text((x + 34, y), NOME_CAT[cat], font=fonte(20, "bold"), fill=(24, 26, 30))
            x += 60 + fonte(20, "bold").getlength(NOME_CAT[cat])
        d.text((x + 20, y), "barra preta = narração estimada", font=fonte(20, "bold"), fill=(24, 26, 30))
        out = self.saida / "timeline.png"
        im.save(out)
        return out

    def roteiro_md(self) -> Path:
        r = self.r
        L = [f"# {r['titulo']}", "", f"_{r['subtitulo']}_ · v{self.versao} · {tc(self.total)} · 16:9 · voz: {r['voz']}", "",
             f"**Status:** {r['status']}", "",
             f"Gerado por `python ferramentas/longo.py {self.slug} --texto` a partir do `roteiro.json`: edite o JSON, não este arquivo.", ""]
        if r.get("estilo"):
            L += ["## Linguagem visual", "", f"Referência: {r['estilo']['referencia']}", ""] + [f"- {x}" for x in r["estilo"]["regras"]] + [""]
        L += ["## Regras", ""] + [f"- {x}" for x in r["regras"]] + ["", "## Dados confirmados do produto", "",
              f"- Ficha: {r['dados_confirmados']['fonte_ficha']}", f"- Etiqueta: {r['dados_confirmados']['fonte_etiqueta']}", "",
              "| Item | Valor |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in r["dados_confirmados"]["itens"].items()]
        if r.get("estimativas"):
            L += ["", "## Estimativas usadas na narrativa", "", "| Uso | Câmeras | Consumo | Autonomia | Rótulo na tela |", "|---|---|---|---|---|"]
            for k, e in r["estimativas"].items():
                L.append(f"| {k} | {e['cameras']} | {e['consumo_w']} W | ≈ {e['autonomia_min']} min | {e['rotulo']} |")
        L += ["", "## Clipes", "", "| Clipe | Início | Duração | Categoria | Título | Status | Narração estimada |", "|---|---|---|---|---|---|---|"]
        for c in r["clipes"]:
            st = c.get("status", "pronto" if c["categoria"] in ("fotos-reais", "grafico") else "")
            L.append(f"| {c['id']} | {tc(c['_ini'])} | {c['dur']} s | {c['categoria']} | {c['titulo']} | {st} | ~{seg_narracao(c):.0f} s |")
        chars = sum(len(limpar(n["texto"])) for c in r["clipes"] for n in c.get("narracao", []))
        L += ["", f"Narração: {chars} caracteres (~{chars / CHARS_POR_S / 60:.1f} min de voz; "
              f"créditos ElevenLabs estimados: {round(chars * 1.15, -2):.0f} com margem de regravação).", ""]
        cap = None
        for c in r["clipes"]:
            if c["_cap"] != cap:
                cap = c["_cap"]
                L += [f"## {cap}", ""]
            L += [f"### {c['id']} · {c['titulo']} ({tc(c['_ini'])}, {c['dur']} s, {c['categoria']})", "",
                  f"**Enquadramento:** {c['enquadramento']}", ""]
            for p in c.get("planos", []):
                extra = f" · foto `{p['foto']}`, zoom {p['zoom'][0]}→{p['zoom'][1]}" if p.get("foto") else ""
                L.append(f"- {p['dur']} s: {p['quadro']}{extra}")
            L.append("")
            for it in c.get("tela", []):
                partes = [it.get("kicker", ""), it.get("grande", ""), " / ".join(it.get("titulo", [])), it.get("sub", "")]
                L.append(f"- Tela {it['de']}–{it['ate']} s: " + " · ".join(p for p in partes if p) + (f" (selo {it['selo']})" if it.get("selo") else ""))
            if c.get("tela"):
                L.append("")
            for n in c.get("narracao", []):
                L += [f"> {n['texto']}", ">"]
            if c.get("narracao"):
                L[-1] = ""
        out = self.pasta / "roteiro.md"
        out.write_text("\n".join(L), encoding="utf-8")
        return out

    def render(self, ini: float = 0.0, fim: float | None = None) -> Path:
        fim = self.total if fim is None else min(fim, self.total)
        nome = f"corte-base-v{self.versao}.mp4" if (ini == 0 and fim == self.total) else f"amostra-v{self.versao}-{ini:g}-{fim:g}.mp4"
        out = self.saida / nome
        k = 2
        while out.exists():  # nunca sobrescreve um corte ou amostra anterior
            out = self.saida / nome.replace(".mp4", f"-r{k}.mp4")
            k += 1
        n = round((fim - ini) * FPS)
        p = subprocess.Popen(
            [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-c:v", "libx264", "-preset", "medium",
             "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.quadro(ini + i / FPS).tobytes())
            if i % (FPS * 10) == 0:
                print(f"  {tc(ini + i / FPS)} / {tc(fim)}", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit("ffmpeg falhou")
        return out


def mixar(pr: "Projeto", video: Path, pasta_audio: Path, entrada: float = 0.6) -> Path:
    """Narração por clipe (pasta_audio/<id>.mp3) posicionada no início de cada clipe + entrada; AAC 48 kHz, -16 LUFS."""
    out = video.with_name(video.stem + "-final.mp4")
    k = 2
    while out.exists():
        out = video.with_name(video.stem + f"-final-r{k}.mp4")
        k += 1
    cmd, filtros, rot = [FFMPEG, "-y", "-v", "error", "-i", str(video)], [], []
    faixas = [(c, next((pasta_audio / f"{c['id']}{e}" for e in (".wav", ".mp3") if (pasta_audio / f"{c['id']}{e}").exists()), None)) for c in pr.r["clipes"]]
    for i, (c, arq) in enumerate([x for x in faixas if x[1]]):
        cmd += ["-i", str(arq)]
        ms = round((c["_ini"] + c.get("entrada", entrada)) * 1000)
        filtros.append(f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
        rot.append(f"[a{i}]")
    filtros.append(f"{''.join(rot)}amix=inputs={len(rot)}:normalize=0:dropout_transition=0,"
                   f"apad,atrim=0:{pr.total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main():
    args = sys.argv[1:]
    slug = args[0]
    pr = Projeto(slug, debug="--debug" in args)
    print("roteiro:", pr.roteiro_md())
    print("timeline:", pr.timeline_png())
    if "--texto" in args:
        return
    if "--quadros" in args:
        for s in args[args.index("--quadros") + 1].split(","):
            q = pr.saida / f"quadro_v{pr.versao}_{float(s):06.1f}.png"
            pr.quadro(float(s)).save(q)
            print("quadro:", q)
        return
    if "--trecho" in args:
        a, b = (float(x) for x in args[args.index("--trecho") + 1].split(","))
        print("amostra:", pr.render(a, b))
        return
    v = pr.render()
    print("corte-base:", v)
    if "--audio" in args:
        print("final:", mixar(pr, v, pr.saida / args[args.index("--audio") + 1]))


if __name__ == "__main__":
    main()
