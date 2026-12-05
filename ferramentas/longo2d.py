"""Vídeo longo (16:9) no padrão 2D dos Shorts: cenário 2D, Vinícius apresentando e o produto recortado (sem o fundo da loja).

Usa o mesmo roteiro.json e a mesma narração do longo.py (as durações não mudam, então o áudio continua sincronizado):
  - clipes de foto     -> cenário "loja-painel", o produto recortado em cima do balcão e o Vinícius em 2D falando
                          (boca pelo áudio da narração); planos com zoom alto viram close do produto recortado
  - fotos por dentro   -> a foto real numa moldura (FOTO REAL), sobre o cenário
  - animações          -> os diagramas do longo_anim.py sobre o cenário escuro do suporte técnico
  - textos da tela     -> cartão branco com sobretítulo verde (padrão dos Shorts)
Recortes do produto: produtos/<produto>/recortes/v2/*.png (fotos sem fundo enviadas pelo Vinícius).

Uso:
    python ferramentas/longo2d.py <slug> --quadros 5,30
    python ferramentas/longo2d.py <slug> --audio audio-v3-ritmo     # saida/<slug>/corte-2d-v<N>-final.mp4
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_cenarios as gc  # noqa: E402
import longo  # noqa: E402
import longo_anim  # noqa: E402
import video as V  # noqa: E402
from longo import BRANCO, FPS, H, PETROLEO, VERDE, W, bahn, lerp, suave  # noqa: E402

AZUL = (34, 55, 75)
CINZA_T = (90, 96, 104)
BALCAO_Y = 806          # topo do balcão do cenário loja-painel (unidades 1920x1080)
PRODUTO_X = 1060
VINI = {"x": 1560, "pe": 1068, "altura": 760}

# foto do roteiro -> recorte sem fundo (produtos/<produto>/recortes/v2, enviados pelo Vinícius em 05/12)
VISTA = {"06-frente.jpeg": "06-frente", "05-frente-diagonal.jpeg": "07-frente-diagonal",
         "07-frente-diagonal-2.jpeg": "04-frente-diagonal-dir", "01-traseira-tomadas.jpeg": "08-traseira",
         "02-traseira-tomadas-etiqueta.jpeg": "08-traseira", "03-traseira-diagonal.jpeg": "05-traseira-diagonal",
         "04-traseira-topo-etiqueta.jpeg": "08-traseira", "15-aberto-geral.jpeg": "11-aberto-cabo",
         "16-aberto-de-cima.jpeg": "10-aberto-cabo-a", "17-aberto-de-cima-2.jpeg": "10-aberto-cabo-a",
         "18-aberto-placa-e-bateria.jpeg": "12-aberto-diagonal"}
for _n in ("08-lateral-1", "09-lateral-2", "10-lateral-3", "11-lateral-4", "12-lateral-5", "13-lateral-traseira", "14-lateral-frente"):
    VISTA[_n + ".jpeg"] = "03-lateral"
# closes por dentro (foto real em moldura): pela foto ou pela palavra do plano
CLOSE_FOTO = {"19-aberto-placa-close.jpeg": "15-close-placa", "20-aberto-bateria-conectores.jpeg": "14-close-bateria",
              "21-aberto-transformador.jpeg": "17-close-transformador", "22-aberto-fiacao-close.jpeg": "16-close-fiacao"}
PALAVRA_CLOSE = [("bateria", "14-close-bateria"), ("transformador", "17-close-transformador"), ("placa", "15-close-placa"),
                 ("tomadas", "16-close-fiacao"), ("ligaç", "16-close-fiacao"), ("fiaç", "16-close-fiacao")]
# ponto do recorte (fração da largura e da altura) que fica no centro do close, pela palavra do plano
FOCO = [("etiqueta", (0.42, 0.62)), ("tomadas", (0.8, 0.74)), ("logo", (0.55, 0.52)), ("cabo", (0.5, 0.9)),
        ("base", (0.5, 0.9)), ("grade", (0.5, 0.5))]


def _por_palavra(texto: str, tabela, padrao):
    t = texto.lower()
    return next((v for k, v in tabela if k in t), padrao)


class Projeto2D(longo.Projeto):
    def __init__(self, slug: str, debug: bool = False):
        super().__init__(slug, debug)
        self.cache2d = (self.saida / "cache2d").resolve()
        self.recortes = self.fotos.parent / "recortes"
        self.ator = V.Ator("vinicius-apresentador", VINI["altura"], self.cache2d, boca_parada="fechada")
        self._bocas = {k: im.resize((round(im.width / V.F), round(im.height / V.F)), Image.LANCZOS)
                       for k, im in self.ator.imgs.items()}
        self._env: dict = {}

    # ------------------------------------------------------------ material
    def cenario(self, nome: str, escuro: float = 0.0, desfoque: int = 0) -> Image.Image:
        k = ("cen", nome, escuro, desfoque)
        if k not in self._cache:
            im = V.carregar_cenario(gc.CENARIOS[nome](), self.cache2d).fundo.resize((W, H), Image.LANCZOS)
            if desfoque:
                im = im.filter(ImageFilter.GaussianBlur(desfoque))
            if escuro:
                im.alpha_composite(Image.new("RGBA", (W, H), PETROLEO + (round(255 * escuro),)))
            self._cache[k] = im.convert("RGBA")
        return self._cache[k]

    def recorte(self, nome: str) -> Image.Image:
        k = ("rec", nome)
        if k not in self._cache:
            self._cache[k] = Image.open(self.recortes / "v2" / f"{nome}.png").convert("RGBA")
        return self._cache[k]

    def envelope(self, c: dict) -> np.ndarray | None:
        if c["id"] not in self._env:
            pasta = self.saida / self.r.get("audio_sync", "")
            arq = next((pasta / f"{c['id']}{e}" for e in (".wav", ".mp3") if (pasta / f"{c['id']}{e}").exists()), None)
            env = None
            if arq:
                bruto = subprocess.run([V.FFMPEG, "-v", "error", "-i", str(arq), "-f", "f32le", "-ac", "1", "-ar", str(V.SR), "-"],
                                       check=True, capture_output=True).stdout
                env = V.envelope(np.frombuffer(bruto, dtype=np.float32).copy())
            self._env[c["id"]] = env
        return self._env[c["id"]]

    def vinicius(self, im: Image.Image, c: dict, t: float, x: float = VINI["x"]):
        env = self.envelope(c)
        nivel = None
        if env is not None:
            i = int((t - c.get("entrada", 0.6)) * FPS)
            if 0 <= i < len(env):
                nivel = float(env[i])
        boca = "fechada" if nivel is None or nivel < 0.12 else "media" if nivel < 0.35 else "aberta" if nivel < 0.7 else "bem"
        img = self._bocas[(boca, self.ator.piscando(c["_ini"] + t))]
        topo = VINI["pe"] - VINI["altura"] * 870 / 900 + 3 * np.sin((c["_ini"] + t) * 1.6)
        im.alpha_composite(img, (round(x - img.width / 2), round(topo)))

    # ------------------------------------------------------------ cenas
    def produto(self, im: Image.Image, pl: dict, p: float, close: bool):
        """Produto recortado: no balcão (plano aberto) ou em close (zoom alto), com sombra."""
        rec = self.recorte(VISTA[pl["foto"]])
        z = lerp(pl["zoom"][0], pl["zoom"][1], suave(p))
        if not close:
            esc = min(0.36 * H * z / rec.height, 780 / rec.width)
            r = rec.resize((round(rec.width * esc), round(rec.height * esc)), Image.LANCZOS)
            x0, y0 = PRODUTO_X - r.width / 2, BALCAO_Y + 6 - r.height
        else:
            esc = 0.47 * H * z / rec.height
            r = rec.resize((round(rec.width * esc), round(rec.height * esc)), Image.LANCZOS)
            fx, fy = _por_palavra(pl.get("quadro", ""), FOCO, (0.5, 0.5))
            a0, a1 = pl["alvo"]
            ax, ay = lerp(a0[0], a1[0], suave(p)) - 230, lerp(a0[1], a1[1], suave(p))
            x0, y0 = ax - fx * r.width, ay - fy * r.height
        som = Image.new("RGBA", (r.width + 160, 120), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse([40, 30, som.width - 40, 90], fill=(0, 0, 0, 120))
        som = som.filter(ImageFilter.GaussianBlur(18))
        im.alpha_composite(som, (round(x0 - 80), round(y0 + r.height - 60)))
        _colar(im, r, round(x0), round(y0))

    def moldura(self, im: Image.Image, nome: str, p: float):
        """Close real por dentro do aparelho (foto sem fundo), numa moldura branca com o aviso FOTO REAL."""
        foto = self.recorte(nome)
        fw, fh = foto.size
        esc = min(1000 / fw, 800 / fh)
        cw, ch = round(fw * esc), round(fh * esc)
        z = 1.0 + 0.08 * suave(p)
        bw, bh = fw / z, fh / z
        bx, by = (fw - bw) / 2, (fh - bh) / 2 + (fh - bh) * 0.3 * (p - 0.5)
        crop = foto.resize((cw, ch), Image.BICUBIC, box=(bx, by, bx + bw, by + bh))
        fundo = Image.new("RGBA", (cw, ch), (24, 30, 32, 255))
        fundo.alpha_composite(crop)
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], 26, fill=255)
        quadro = Image.new("RGBA", (cw + 28, ch + 28), (0, 0, 0, 0))
        ImageDraw.Draw(quadro).rounded_rectangle([0, 0, cw + 27, ch + 27], 36, fill=(255, 255, 255, 255))
        quadro.paste(fundo, (14, 14), mask)
        som = Image.new("RGBA", (quadro.width + 80, quadro.height + 80), (0, 0, 0, 0))
        ImageDraw.Draw(som).rounded_rectangle([40, 50, quadro.width + 40, quadro.height + 60], 40, fill=(0, 0, 0, 110))
        som = som.filter(ImageFilter.GaussianBlur(20))
        x, y = 1860 - quadro.width, max((H - quadro.height) // 2 + 40, 150)
        im.alpha_composite(som, (x - 40, y - 40))
        im.alpha_composite(quadro, (x, y))
        d = ImageDraw.Draw(im)
        f = bahn(26, "SemiBold")
        txt = "FOTO REAL · ABERTO DESLIGADO DA TOMADA"
        w = f.getlength(txt) + 40
        lx = min(x, 1860 - w)
        d.rounded_rectangle([lx, y - 62, lx + w, y - 16], 23, fill=PETROLEO + (240,))
        d.text((lx + 20, y - 55), txt, font=f, fill=VERDE)

    def video_real(self, im: Image.Image, c: dict, t: float):
        """Gravação real de câmera numa moldura branca grande."""
        qs = self._cache.setdefault(("arq", c["id"]), self.quadros_arquivo(c))
        fr = Image.open(qs[min(int((c.get("trecho_ini", 0) + t) * FPS), len(qs) - 1)]).convert("RGBA")
        cw, ch = 1500, 844
        fr = fr.resize((cw, ch), Image.BICUBIC)
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], 22, fill=255)
        quadro = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
        ImageDraw.Draw(quadro).rounded_rectangle([0, 0, cw + 23, ch + 23], 32, fill=(255, 255, 255, 255))
        quadro.paste(fr, (12, 12), mask)
        x, y = (W - quadro.width) // 2, 172
        som = Image.new("RGBA", (quadro.width + 80, quadro.height + 80), (0, 0, 0, 0))
        ImageDraw.Draw(som).rounded_rectangle([40, 50, quadro.width + 40, quadro.height + 60], 40, fill=(0, 0, 0, 120))
        im.alpha_composite(som.filter(ImageFilter.GaussianBlur(20)), (x - 40, y - 40))
        im.alpha_composite(quadro, (x, y))

    def fundo_anim(self, c: dict) -> Image.Image:
        k = ("fundo_anim2d",)
        if k not in self._cache:
            base = self.cenario("suporte-tecnico", escuro=0.78, desfoque=18).copy()
            base.alpha_composite(self._sombra_texto())
            self._cache[k] = base.convert("RGB").resize((W * longo_anim.S, H * longo_anim.S), Image.BILINEAR)
        return self._cache[k]

    # ------------------------------------------------------------ texto (cartão branco dos Shorts)
    def cartao(self, im: Image.Image, it: dict, t: float):
        a = suave((t - it["de"]) / 0.45) * (1 - suave((t - (it["ate"] - 0.35)) / 0.35))
        if a <= 0.01:
            return
        larg = 720
        linhas = []
        if it.get("kicker"):
            for ln in V.texto_quebrado(it["kicker"], bahn(30, "SemiBold"), larg - 80):
                linhas.append((ln, bahn(30, "SemiBold"), VERDE, 10))
        if it.get("grande"):
            linhas.append((it["grande"], bahn(150), VERDE, 0))
        tit = it.get("titulo", [])
        ft = bahn(70 if all(len(s) <= 16 for s in tit) else 58)
        for i, s in enumerate(tit):
            for ln in V.texto_quebrado(s, ft, larg - 80):
                linhas.append((ln, ft, AZUL if i == 0 else VERDE, 4))
        if it.get("sub"):
            for ln in V.texto_quebrado(it["sub"], bahn(34, "SemiBold"), larg - 80):
                linhas.append((ln, bahn(34, "SemiBold"), CINZA_T, 6))
        alt = sum(f.size + e for _, f, _, e in linhas) + 70
        card = Image.new("RGBA", (larg + 40, alt + 46), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle([24, 32, larg + 24, alt + 32], 34, fill=(0, 0, 0, 70))
        d.rounded_rectangle([20, 20, larg + 20, alt + 20], 34, fill=(255, 255, 255, 250))
        d.rounded_rectangle([20, 20, 34, alt + 20], 7, fill=VERDE)
        y = 54
        for s, f, cor, e in linhas:
            d.text((64, y), s, font=f, fill=cor)
            y += f.size + e
        sobe = round((1 - suave((t - it["de"]) / 0.45)) * 24)
        if a < 0.99:
            card.putalpha(card.getchannel("A").point(lambda v: round(v * a)))
        y0 = H - card.height - 24 if it.get("pos") == "baixo" else 170
        im.alpha_composite(card, (70, y0 + sobe))
        if it.get("selo"):
            self.selo(ImageDraw.Draw(im), it["selo"], VERDE, contorno=True)

    # ------------------------------------------------------------ quadro
    def quadro(self, tg: float) -> Image.Image:
        c, t = self.clipe_em(tg)
        an = c.get("anim")
        if an and t >= an["_de"]:
            im = self.animacao(c, t)
            self.marca(im)
            for it in c.get("tela", []):
                self.texto(im, it, t)
            if c["categoria"] != "chatgpt" and c.get("selo"):
                self.selo(ImageDraw.Draw(im), c["selo"], VERDE, contorno=True)
            return im.convert("RGB")
        if c["categoria"] == "video-real":
            im = self.cenario("loja-painel", escuro=0.6, desfoque=14).copy()
            self.video_real(im, c, t)
            self.marca(im)
            for it in c.get("tela", []):
                self.cartao(im, it, t)
            self.selo(ImageDraw.Draw(im), c["selo"], (232, 64, 52), contorno=False)
            return im.convert("RGB")
        fotos = [p for p in c.get("planos", []) if "foto" in p]
        pl, p = self.plano_em({"planos": fotos}, t) if fotos else (None, 0)
        close = bool(pl) and pl["zoom"][0] >= 1.95
        dentro = bool(pl) and pl["foto"][:2].isdigit() and int(pl["foto"][:2]) >= 15
        if pl and (pl["foto"] in CLOSE_FOTO or (dentro and close)):
            im = self.cenario("loja-painel", escuro=0.25, desfoque=8).copy()
            nome = CLOSE_FOTO.get(pl["foto"]) or _por_palavra(pl.get("quadro", ""), PALAVRA_CLOSE, "15-close-placa")
            self.moldura(im, nome, p)
        elif pl and pl["foto"] in VISTA:
            im = self.cenario("loja-painel", escuro=0.35 if close else 0.0, desfoque=10 if close else 0).copy()
            self.produto(im, pl, p, close)
            if not close:
                self.vinicius(im, c, t)
        else:
            im = self.cenario("loja-painel").copy()
            self.vinicius(im, c, t)
        self.marca(im)
        for it in c.get("tela", []):
            self.cartao(im, it, t)
        if c.get("selo") and c["categoria"] != "chatgpt":
            self.selo(ImageDraw.Draw(im), c["selo"], VERDE, contorno=True)
        return im.convert("RGB")

    def marca(self, im: Image.Image):
        if self.logo:
            lg = self._cache.setdefault("logo2d", self.logo.resize((round(self.logo.width * 0.8), round(self.logo.height * 0.8))))
            pl = Image.new("RGBA", (lg.width + 40, lg.height + 24), (0, 0, 0, 0))
            ImageDraw.Draw(pl).rounded_rectangle([0, 0, pl.width - 1, pl.height - 1], 22, fill=PETROLEO + (215,))
            pl.alpha_composite(lg, (20, 12))
            im.alpha_composite(pl, (70, 40))

    def render(self, ini: float = 0.0, fim: float | None = None) -> Path:
        out = super().render(ini, fim)
        base = out.name.replace("corte-base", "corte-2d").replace("amostra", "amostra-2d")
        novo, k = out.with_name(base), 2
        while novo.exists():  # nunca sobrescreve
            novo = out.with_name(base.replace(".mp4", f"-r{k}.mp4"))
            k += 1
        out.rename(novo)
        return novo


def _colar(base: Image.Image, im: Image.Image, x: int, y: int):
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(im.width, base.width - x), min(im.height, base.height - y)
    if ex > sx and ey > sy:
        base.alpha_composite(im.crop((sx, sy, ex, ey)), (x + sx, y + sy))


def mixar_musica(pr: "Projeto2D", video: Path, pasta_audio: Path, musica: Path, volume: float = 0.20) -> Path:
    """Narração por clipe + música de fundo em loop, que abaixa sozinha quando a voz entra (sidechain)."""
    out = video.with_name(video.stem + "-musica.mp4")
    k = 2
    while out.exists():
        out = video.with_name(video.stem + f"-musica-r{k}.mp4")
        k += 1
    cmd, filtros, rot = [V.FFMPEG, "-y", "-v", "error", "-i", str(video)], [], []
    faixas = [(c, next((pasta_audio / f"{c['id']}{e}" for e in (".wav", ".mp3") if (pasta_audio / f"{c['id']}{e}").exists()), None))
              for c in pr.r["clipes"]]
    faixas = [x for x in faixas if x[1]]
    for i, (c, arq) in enumerate(faixas):
        cmd += ["-i", str(arq)]
        ms = round((c["_ini"] + c.get("entrada", 0.6)) * 1000)
        filtros.append(f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
        rot.append(f"[a{i}]")
    n = len(faixas) + 1
    total = pr.total
    cmd += ["-stream_loop", "-1", "-i", str(musica)]
    filtros.append(f"{''.join(rot)}amix=inputs={len(rot)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f},asplit=2[voz][chave]")
    filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={volume},"
                   f"afade=t=in:d=2,afade=t=out:st={total - 5:.3f}:d=5[mus]")
    filtros.append("[mus][chave]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=600:makeup=1[musduck]")
    filtros.append("[voz][musduck]amix=inputs=2:normalize=0:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main():
    args = sys.argv[1:]
    pr = Projeto2D(args[0])
    if "--quadros" in args:
        for s in args[args.index("--quadros") + 1].split(","):
            q = pr.saida / f"quadro_2d_{float(s):06.1f}.png"
            pr.quadro(float(s)).save(q)
            print("quadro:", q)
        return
    if "--trecho" in args:
        a, b = (float(x) for x in args[args.index("--trecho") + 1].split(","))
        print("amostra:", pr.render(a, b))
        return
    if "--mixar" in args:  # só refaz o áudio: --mixar <video_sem_som> --audio <pasta> --musica <arquivo>
        v = Path(args[args.index("--mixar") + 1])
        print("final:", mixar_musica(pr, v, pr.saida / args[args.index("--audio") + 1], Path(args[args.index("--musica") + 1])))
        return
    v = pr.render()
    print("corte:", v)
    if "--audio" in args:
        print("final:", longo.mixar(pr, v, pr.saida / args[args.index("--audio") + 1]))


if __name__ == "__main__":
    main()
