"""Vídeo 55 — Clonaram o controle do meu portão. Ver ferramentas/fabrica.py para o uso."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ferramentas"))
import cartoes_demo as demo  # noqa: E402
from fabrica import produzir  # noqa: E402

produzir(__file__, {"codigo_fixo": demo.codigo_fixo, "codigo_rolante": demo.codigo_rolante})
