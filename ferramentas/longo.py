"""Vídeos longos horizontais (16:9): corte-base, timeline e roteiro de leitura.

Separado do motor dos Shorts (video.py/fabrica.py continuam 1080x1920 e não mudam).
Usa só ajudantes do video.py (fontes, easing, ffmpeg).

Uso:
    python ferramentas/longo.py <slug>                 # saida/<slug>/corte-base.mp4 + timeline.png + videos/<slug>/roteiro.md
    python ferramentas/longo.py <slug> --quadros 5,30  # só salva os quadros desses segundos (revisão)
    python ferramentas/longo.py <slug> --texto         # só gera roteiro.md e timeline.png

O roteiro fica em videos/<slug>/roteiro.json (clipes com categoria, duração, enquadramento e narração).
Enquanto não há material filmado nem narração, cada clipe vira um espaço marcado:
  take-bancada      -> cartão laranja "FALTA FILMAR"
  chatgpt-simulacao -> cartão roxo, com selo SIMULAÇÃO fixo
  grafico           -> cartão azul "GRÁFICO DO MOTOR"
  fotos-reais       -> montado de verdade com as fotos do produto (zoom lento e vista explodida)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from video import FFMPEG, fonte, suave, texto_quebrado  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
W, H, FPS = 1920, 1080, 30
CHARS_POR_S = 16.0  # ritmo medido da voz clonada do Vinícius nos Shorts 19, 21 e 30

COR = {
    "take-bancada": (242, 140, 40), "chatgpt-simulacao": (124, 77, 190),
    "grafico": (43, 123, 185), "fotos-reais": (31, 174, 90),
}
NOME_CAT = {
    "take-bancada": "TAKE DE BANCADA: FALTA FILMAR", "chatgpt-simulacao": "CLIPE CHATGPT: SIMULAÇÃO",
    "grafico": "GRÁFICO DO MOTOR", "fotos-reais": "FOTOS REAIS (PR #21)",
}
FUNDO = (22, 25, 30)
BRANCO = (255, 255, 255)
CINZA = (170, 176, 184)


def tc(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


def limpar(txt: str) -> str:
    return re.sub(r"\[(?![A-Z_0-9]+\])[^\]]*\]\s*", "", txt).strip()


def texto_clipe(c: dict) -> str:
    return " ".join(limpar(n.get("legenda", n["texto"])) for n in c.get("narracao", []))


def seg_narracao(c: dict) -> float:
    return sum(len(limpar(n["texto"])) for n in c.get("narracao", [])) / CHARS_POR_S


class Projeto:
    def __init__(self, slug: str):
        self.slug = slug
        self.pasta = RAIZ / "videos" / slug
        self.r = json.loads((self.pasta / "roteiro.json").read_text(encoding="utf-8"))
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

    # ------------------------------------------------------------ imagens
    def foto(self, nome: str) -> Image.Image:
        if nome not in self._cache:
            self._cache[nome] = Image.open(self.fotos / nome).convert("RGB")
        return self._cache[nome]

    def fundo_foto(self, nome: str) -> Image.Image:
        k = ("fundo", nome)
        if k not in self._cache:
            im = self.foto(nome)
            esc = max(W / im.width, H / im.height)
            im = im.resize((round(im.width * esc), round(im.height * esc)))
            im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
            im = im.filter(ImageFilter.GaussianBlur(28))
            self._cache[k] = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.55)
        return self._cache[k]

    # ------------------------------------------------------------ desenho
    def base_cartao(self, c: dict) -> Image.Image:
        """Espaço marcado (estático) de um clipe que ainda não existe."""
        k = ("cartao", c["id"])
        if k in self._cache:
            return self._cache[k]
        cor = COR[c["categoria"]]
        im = Image.new("RGB", (W, H), FUNDO)
        d = ImageDraw.Draw(im)
        for x in range(-H, W, 60):  # hachura discreta = "espaço vazio"
            d.line([(x, H), (x + H, 0)], fill=(30, 34, 40), width=14)
        d.rectangle([120, 150, W - 120, H - 230], fill=(28, 31, 37), outline=cor, width=6)
        d.rectangle([120, 150, W - 120, 225], fill=cor)
        d.text((150, 162), f"ESPAÇO {c['id']} · {NOME_CAT[c['categoria']]}", font=fonte(44), fill=BRANCO)
        d.text((150, 250), c["titulo"], font=fonte(58), fill=BRANCO)
        y = 335
        for ln in texto_quebrado(c["enquadramento"], fonte(30, "bold"), W - 320)[:4]:
            d.text((150, y), ln, font=fonte(30, "bold"), fill=CINZA)
            y += 40
        y += 14
        for p in c.get("planos", [])[:5]:
            ln = texto_quebrado(f"{p['dur']} s · {p['quadro']}", fonte(28, "bold"), W - 340)[0]
            d.text((170, y), "• " + ln, font=fonte(28, "bold"), fill=BRANCO)
            y += 40
        self._cache[k] = im
        return im

    def kenburns(self, nomes: list[str], t: float, dur: float) -> Image.Image:
        n = len(nomes)
        i = min(int(t / (dur / n)), n - 1)
        p = (t - i * dur / n) / (dur / n)
        nome = nomes[i]
        base = self.fundo_foto(nome).copy()
        im = self.foto(nome)
        alt = 1000 if im.height >= im.width else 760
        esc = alt / im.height * (1.0 + 0.08 * suave(p))
        fg = im.resize((round(im.width * esc), round(im.height * esc)), Image.BILINEAR)
        x = (W - fg.width) // 2 + round((p - 0.5) * 40 * (1 if i % 2 else -1))
        base.paste(fg, (x, (H - fg.height) // 2 + 20))
        return base

    def explodida(self, c: dict, t: float, dur: float) -> Image.Image:
        e = c["explodida"]
        im = self.foto(e["foto"])
        esc = 1000 / im.height
        ox, oy = (W - round(im.width * esc)) // 2, 60
        base = self.fundo_foto(e["foto"]).copy()
        escura = im.resize((round(im.width * esc), round(im.height * esc)), Image.BILINEAR)
        base.paste(Image.blend(escura, Image.new("RGB", escura.size, (0, 0, 0)), 0.65), (ox, oy))
        d = ImageDraw.Draw(base)
        n = len(e["pecas"])
        for j, pc in enumerate(e["pecas"]):
            p = suave((t - 1.0 - j * 0.9) / 2.2)  # cada peça sai em sequência
            x0, y0, x1, y1 = pc["caixa"]
            peca = im.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * esc), round((y1 - y0) * esc)), Image.BILINEAR)
            dx, dy = pc["dir"]
            px = ox + round(x0 * esc + dx * 230 * p)
            py = oy + round(y0 * esc + dy * 120 * p)
            d.rectangle([px - 4, py - 4, px + peca.width + 3, py + peca.height + 3], outline=COR["fotos-reais"], width=3)
            base.paste(peca, (px, py))
            if p > 0.6:
                f = fonte(30)
                tx = px + peca.width + 18 if dx >= 0 else px - 18 - f.getlength(pc["nome"])
                ty = py + peca.height // 2 - 20
                tx = min(max(tx, 20), W - 20 - f.getlength(pc["nome"]))
                d.rounded_rectangle([tx - 12, ty - 6, tx + f.getlength(pc["nome"]) + 12, ty + 42], 8, fill=(0, 0, 0))
                d.text((tx, ty), pc["nome"], font=f, fill=BRANCO)
        _ = n
        d.text((60, 115), "Aberto desligado da tomada, só para foto · Vista explodida feita a partir da foto real",
               font=fonte(26, "bold"), fill=(242, 194, 48))
        return base

    def quadros_arquivo(self, c: dict) -> list[Path]:
        """Clipe pronto (ex.: ChatGPT) em saida/<slug>/clipes/: extrai os quadros uma vez para o cache."""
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

    def quadro_clipe(self, c: dict, t: float) -> Image.Image:
        dur = c["dur"]
        if c.get("arquivo"):
            qs = self._cache.setdefault(("arq", c["id"]), self.quadros_arquivo(c))
            if qs:  # segura o último quadro se o espaço for maior que o clipe
                return Image.open(qs[min(int(t * FPS), len(qs) - 1)]).convert("RGB")
        if c["categoria"] != "fotos-reais":
            return self.base_cartao(c).copy()
        if "explodida" in c and t < dur / 2:
            return self.explodida(c, t, dur / 2)
        if "explodida" in c:
            im = self.kenburns(c["fotos"][1:], t - dur / 2, dur / 2)
        else:
            im = self.kenburns(c["fotos"], t, dur)
        self.cartoes(im, c, t)
        return im

    def cartoes(self, im: Image.Image, c: dict, t: float):
        """Cartões de texto à esquerda (título, dados da ficha), entrando um a um."""
        itens = c.get("cartoes", [])
        if not itens:
            return
        d = ImageDraw.Draw(im, "RGBA")
        y = 150
        passo = (c["dur"] * 0.8) / len(itens)
        for i, it in enumerate(itens):
            a = suave((t - i * passo) / 0.5)
            if a <= 0:
                break
            f = fonte(it.get("tam", 38))
            linhas = texto_quebrado(it["texto"], f, 560)
            alt = len(linhas) * (f.size + 10) + 24
            x = 60 - round((1 - a) * 80)
            d.rounded_rectangle([x, y, x + 600, y + alt], 14, fill=(0, 0, 0, round(190 * a)))
            d.rectangle([x, y, x + 8, y + alt], fill=COR["fotos-reais"] + (round(255 * a),))
            yy = y + 12
            for ln in linhas:
                d.text((x + 26, yy), ln, font=f, fill=(255, 255, 255, round(255 * a)))
                yy += f.size + 10
            if it.get("fonte"):
                d.text((x + 26, yy - 4), it["fonte"], font=fonte(20, "bold"), fill=(170, 176, 184, round(255 * a)))
                alt += 22
            y += alt + 14

    def sobrepor(self, im: Image.Image, c: dict, t: float):
        d = ImageDraw.Draw(im, "RGBA")
        cor = COR[c["categoria"]]
        # barra de topo: capítulo + clipe
        d.rectangle([0, 0, W, 64], fill=(0, 0, 0, 170))
        d.text((30, 12), f"{c['_cap'].upper()}", font=fonte(34), fill=BRANCO)
        tag = f"{c['id']} · {NOME_CAT[c['categoria']]}"
        d.rounded_rectangle([W - 40 - fonte(28).getlength(tag) - 24, 12, W - 30, 54], 10, fill=cor)
        d.text((W - 40 - fonte(28).getlength(tag) - 12, 15), tag, font=fonte(28), fill=BRANCO)
        if c["categoria"] == "chatgpt-simulacao":
            d.rounded_rectangle([W - 330, 90, W - 40, 160], 12, fill=(226, 59, 48))
            d.text((W - 312, 98), "SIMULAÇÃO", font=fonte(46), fill=BRANCO)
        # legenda da narração (paginada pelo tempo do clipe)
        txt = texto_clipe(c)
        if txt:
            f = fonte(34, "bold")
            linhas = texto_quebrado(txt, f, W - 320)
            pags = [linhas[i:i + 2] for i in range(0, len(linhas), 2)]
            pg = pags[min(int(t / c["dur"] * len(pags)), len(pags) - 1)]
            y = H - 150
            d.rectangle([0, y - 14, W, H - 40], fill=(0, 0, 0, 175))
            for ln in pg:
                x = 160
                for parte in re.split(r"(\[[A-Z_0-9]+\])", ln):  # medições pendentes em amarelo
                    if not parte:
                        continue
                    d.text((x, y), parte, font=f, fill=(242, 194, 48) if parte.startswith("[") else BRANCO)
                    x += f.getlength(parte)
                y += 44
        # régua de tempo
        tg = c["_ini"] + t
        d.rectangle([0, H - 40, W, H], fill=(0, 0, 0, 220))
        for o in self.r["clipes"]:
            x0, x1 = o["_ini"] / self.total * W, (o["_ini"] + o["dur"]) / self.total * W
            d.rectangle([x0 + 1, H - 30, x1 - 1, H - 10], fill=COR[o["categoria"]] + (255 if o is c else 110,))
        d.line([(tg / self.total * W, H - 40), (tg / self.total * W, H)], fill=BRANCO, width=4)
        est = seg_narracao(c)
        info = f"{tc(tg)} / {tc(self.total)}   clipe {tc(t)}/{tc(c['dur'])}   narração ~{est:.0f}s"
        d.rectangle([0, 64, fonte(26, 'bold').getlength(info) + 50, 104], fill=(0, 0, 0, 150))
        d.text((25, 70), info, font=fonte(26, "bold"), fill=(255, 80, 70) if est > c["dur"] else CINZA)

    def quadro(self, tg: float) -> Image.Image:
        for c in self.r["clipes"]:
            if tg < c["_ini"] + c["dur"]:
                break
        t = tg - c["_ini"]
        im = self.quadro_clipe(c, t)
        self.sobrepor(im, c, t)
        return im

    # ------------------------------------------------------------ saídas
    def timeline_png(self) -> Path:
        larg, alt = 2400, 190 + 70 * len(self.r["clipes"])
        im = Image.new("RGB", (larg, alt), BRANCO)
        d = ImageDraw.Draw(im)
        d.text((30, 20), f"{self.r['titulo']} · {tc(self.total)} · timeline 16:9", font=fonte(36), fill=(24, 26, 30))
        x0, x1 = 760, larg - 190
        for k in range(0, int(self.total) + 1, 30):
            x = x0 + k / self.total * (x1 - x0)
            d.line([(x, 80), (x, alt - 20)], fill=(225, 228, 232))
            d.text((x - 20, 75), tc(k), font=fonte(18, "bold"), fill=(120, 126, 134))
        for i, c in enumerate(self.r["clipes"]):
            y = 110 + i * 70
            d.text((30, y + 8), f"{c['id']}  {c['titulo'][:40]}", font=fonte(26, "bold"), fill=(24, 26, 30))
            a = x0 + c["_ini"] / self.total * (x1 - x0)
            b = x0 + (c["_ini"] + c["dur"]) / self.total * (x1 - x0)
            d.rounded_rectangle([a, y, b, y + 50], 8, fill=COR[c["categoria"]])
            est = seg_narracao(c) / c["dur"] * (b - a)
            d.rectangle([a, y + 40, a + min(est, b - a), y + 50], fill=(24, 26, 30))
            d.text((b + 10, y + 12), f"{tc(c['_ini'])} · {c['dur']} s", font=fonte(20, "bold"), fill=(90, 96, 104))
        y = alt - 40
        x = 30
        for cat, cor in COR.items():
            d.rectangle([x, y, x + 26, y + 26], fill=cor)
            d.text((x + 34, y), NOME_CAT[cat], font=fonte(20, "bold"), fill=(24, 26, 30))
            x += 60 + fonte(20, "bold").getlength(NOME_CAT[cat])
        d.text((x + 20, y), "barra preta = narração estimada", font=fonte(20, "bold"), fill=(24, 26, 30))
        out = self.saida / "timeline.png"
        im.save(out)
        return out

    def roteiro_md(self) -> Path:
        r = self.r
        L = [f"# {r['titulo']}", "", f"_{r['subtitulo']}_ · {tc(self.total)} · 16:9 · voz: {r['voz']}", "",
             f"**Status:** {r['status']}", "", "Gerado por `python ferramentas/longo.py {}` a partir do `roteiro.json`: "
             "edite o JSON, não este arquivo.".format(self.slug), "", "## Regras", ""]
        L += [f"- {x}" for x in r["regras"]]
        L += ["", "## Dados confirmados do produto", "", f"- Ficha: {r['dados_confirmados']['fonte_ficha']}",
              f"- Etiqueta: {r['dados_confirmados']['fonte_etiqueta']}", ""]
        L += [f"| {k} | {v} |" if i else f"| Item | Valor |\n|---|---|\n| {k} | {v} |"
              for i, (k, v) in enumerate(r["dados_confirmados"]["itens"].items())]
        L += ["", "## Clipes", "", "| Clipe | Início | Duração | Categoria | Título | Narração estimada |", "|---|---|---|---|---|---|"]
        for c in r["clipes"]:
            L.append(f"| {c['id']} | {tc(c['_ini'])} | {c['dur']} s | {c['categoria']} | {c['titulo']} | ~{seg_narracao(c):.0f} s |")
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
                L.append(f"- {p['dur']} s: {p['quadro']}")
            if c.get("planos"):
                L.append("")
            if c.get("fotos"):
                L += ["**Fotos:** " + ", ".join(f"`{f}`" for f in c["fotos"]), ""]
            if c.get("prompt_sugerido"):
                L += [f"**Prompt sugerido (ChatGPT):** {c['prompt_sugerido']}", ""]
            for n in c.get("narracao", []):
                L.append(f"> {n['texto']}")
                L.append(">")
            if c.get("narracao"):
                L.pop()
                L.append("")
        out = self.pasta / "roteiro.md"
        out.write_text("\n".join(L), encoding="utf-8")
        return out

    def render(self):
        out = self.saida / "corte-base.mp4"
        n = round(self.total * FPS)
        p = subprocess.Popen(
            [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.quadro(i / FPS).tobytes())
            if i % (FPS * 30) == 0:
                print(f"  {tc(i / FPS)} / {tc(self.total)}", flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit("ffmpeg falhou")
        return out


def main():
    slug = sys.argv[1]
    pr = Projeto(slug)
    print("roteiro:", pr.roteiro_md())
    print("timeline:", pr.timeline_png())
    if "--texto" in sys.argv:
        return
    if "--quadros" in sys.argv:
        for s in sys.argv[sys.argv.index("--quadros") + 1].split(","):
            q = pr.saida / f"quadro_{float(s):06.1f}.png"
            pr.quadro(float(s)).save(q)
            print("quadro:", q)
        return
    print("corte-base:", pr.render())


if __name__ == "__main__":
    main()
