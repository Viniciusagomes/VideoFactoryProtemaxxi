"""Vídeo 59 — Quem ainda vê as suas câmeras?. Ver ferramentas/fabrica.py para o uso."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ferramentas"))
import cartoes_demo as demo  # noqa: E402
from fabrica import produzir  # noqa: E402

produzir(__file__, {"usuarios": demo.usuarios, "usuarios_limpa": demo.usuarios_limpa})
