"""Vídeo 54 — Trocaram a internet e as câmeras sumiram. Ver ferramentas/fabrica.py para o uso."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ferramentas"))
import cartoes_demo as demo  # noqa: E402
from fabrica import produzir  # noqa: E402

produzir(__file__, {"rede_antiga": demo.rede_antiga, "rede_igual": demo.rede_igual})
