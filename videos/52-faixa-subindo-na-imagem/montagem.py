"""Vídeo 52 — Tem uma faixa subindo na imagem. Ver ferramentas/fabrica.py para o uso."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ferramentas"))
import cartoes_demo as demo  # noqa: E402
from fabrica import produzir  # noqa: E402

produzir(__file__, {"tela_faixa": demo.tela_faixa, "loop_terra": demo.loop_terra})
