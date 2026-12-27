"""Mantener separada la evaluación retrospectiva del banco 490."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos492"
HISTORY = WORK.parent / "ciclos486"
