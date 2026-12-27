"""Inspección local, sin guardar el archivo ni exportar predicciones internas."""

from pathlib import Path
import argparse
import sys

# Posponer registro para no ocultar reconstruir168 del motor retrospectivo.
sys.path.append(str(Path(__file__).resolve().parents[1] / "Ciclos198/registro"))
from sello214 import verify
from causal198 import seguimiento, atlas80
from temporal215 import run
from lector214 import analyze


def describe(ev):
    if not ev:
        return "Sin cifra"
    value = "≥8 s" if ev["t90"] >= 8 else f"{ev['t90']:.2f} s"
    return f"{value} · confirmación a los {ev['at'] - ev['onset']:.3f} s de la retirada estimada"


def inspect(path):
    verify()
    atlas80.torch.set_num_threads(1)
    print("Solo investigación · resultados experimentales")
    t, x = atlas80.decode(path)
    if len(t) < 2:
        print("Sin cifra · No se pudieron decodificar suficientes fotogramas")
        return
    print(f"Duración observada {t[-1] - t[0]:.3f} s · {len(t)} cuadros")
    state, why = seguimiento(t, x)
    if state is None:
        print("211 · Sin cifra ·", why)
    else:
        seg, p, *_ = state
        raw = atlas80.extract(path, seg, p)
        r = run(raw[None], [seg["start"]])[0]
        print("211 adaptativa ·", describe(r["variable"]))
        print("211 fija ·", describe(r["fixed"]))
    r = analyze(path)
    print("214 ·", describe(r["214"]), "" if r["214"] else "· " + r["route214"])
    if t[-1] - t[0] < 9.9:
        print(
            "El archivo completo dura menos que la ventana posterior de 9,9 s exigida por el lector retrospectivo."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archivo", type=Path)
    inspect(parser.parse_args().archivo)
