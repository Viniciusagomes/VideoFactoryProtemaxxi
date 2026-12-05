"""Legendas do vídeo longo a partir do roteiro.json (texto exato da narração), sincronizadas pelas falas do áudio.

Gera saida/<slug>/legendas-v<N>.srt (para subir no YouTube) e legendas-v<N>.ass (para gravar na imagem).
Uso:
    python ferramentas/legendas_longo.py <slug>
    python ferramentas/legendas_longo.py <slug> --gravar <video.mp4>     # grava a legenda na imagem (arquivo novo)
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import longo  # noqa: E402

MAX_LINHA = 42


def pedacos(txt: str) -> list[str]:
    """Quebra o texto em legendas de até 2 linhas, preferindo cortar no fim de frase ou vírgula."""
    frases = re.split(r"(?<=[.!?…:])\s+", txt.strip())
    out = []
    for fr in frases:
        palavras, atual = fr.split(), ""
        for p in palavras:
            teste = f"{atual} {p}".strip()
            if len(teste) <= 2 * MAX_LINHA:
                atual = teste
            else:
                out.append(atual)
                atual = p
        if atual:
            out.append(atual)
    # junta pedaços muito curtos com o seguinte
    res = []
    for p in out:
        if res and len(res[-1]) < 18 and len(res[-1]) + len(p) + 1 <= 2 * MAX_LINHA:
            res[-1] += " " + p
        else:
            res.append(p)
    return res


def duas_linhas(p: str) -> str:
    if len(p) <= MAX_LINHA:
        return p
    meio = len(p) // 2
    cortes = [i for i, ch in enumerate(p) if ch == " "]
    i = min(cortes, key=lambda k: abs(k - meio))
    return p[:i] + "\n" + p[i + 1:]


def t_fracao(pr: longo.Projeto, c: dict, f: float) -> float:
    k = ("fala", c["id"])
    if k not in pr._cache:
        pr._cache[k] = pr.trechos_fala(c)
    fala, _ = pr._cache[k]
    alvo = f * sum(b - a for a, b in fala)
    for a, b in fala:
        if alvo <= b - a:
            return a + alvo
        alvo -= b - a
    return fala[-1][1]


def eventos(pr: longo.Projeto):
    ev = []
    for c in pr.r["clipes"]:
        for n in c.get("narracao", []):
            txt = n.get("legenda") or longo.limpar(n["texto"])
            ps = pedacos(txt)
            ent = c["_ini"] + c.get("entrada", 0.6)
            pos, ini = 0, []
            for p in ps:
                j = txt.find(p, pos)
                ini.append(j / len(txt))
                pos = j + len(p)
            for i, p in enumerate(ps):
                a = ent + t_fracao(pr, c, ini[i])
                b = ent + (t_fracao(pr, c, ini[i + 1]) if i + 1 < len(ps) else t_fracao(pr, c, 1.0)) + (0.0 if i + 1 < len(ps) else 0.25)
                ev.append((a, b - 0.04, duas_linhas(p), c))
    return ev


def tc_srt(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def tc_ass(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def main():
    args = sys.argv[1:]
    pr = longo.Projeto(args[0])
    ev = eventos(pr)
    base = pr.saida / f"legendas-v{pr.versao}"
    srt = "\n".join(f"{i + 1}\n{tc_srt(a)} --> {tc_srt(b)}\n{t}\n" for i, (a, b, t, _) in enumerate(ev))
    base.with_suffix(".srt").write_text(srt, encoding="utf-8")
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
           "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: Leg,Bahnschrift,50,&H00FFFFFF,&H00FFFFFF,&H00141A05,&H96141A05,-1,0,0,0,100,100,0,0,3,14,0,2,80,540,46,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    linhas = []
    for a, b, t, c in ev:
        ml = 860 if c["categoria"] == "video-real" else 0  # nos vídeos reais o cartão fica embaixo à esquerda
        linhas.append(f"Dialogue: 0,{tc_ass(a)},{tc_ass(b)},Leg,,{ml},0,0,,{t.replace(chr(10), chr(92) + 'N')}")
    base.with_suffix(".ass").write_text(cab + "\n".join(linhas) + "\n", encoding="utf-8-sig")
    print("srt:", base.with_suffix(".srt"), "|", len(ev), "legendas")
    if "--gravar" in args:
        v = Path(args[args.index("--gravar") + 1])
        out = v.with_name(v.stem + "-legendado.mp4")
        k = 2
        while out.exists():
            out = v.with_name(v.stem + f"-legendado-r{k}.mp4")
            k += 1
        ass = str(base.with_suffix(".ass").resolve()).replace("\\", "/").replace(":", "\:")
        filtro = "ass='" + ass + "':fontsdir='C" + chr(92) + ":/Windows/Fonts'"
        subprocess.run([longo.FFMPEG, "-y", "-v", "error", "-i", str(v), "-vf", filtro,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy",
                        "-movflags", "+faststart", str(out)], check=True)
        print("legendado:", out)


if __name__ == "__main__":
    main()
