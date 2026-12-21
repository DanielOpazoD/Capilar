"""Visor local de la discrepancia entre candidatos. No copia ni sube video."""

from pathlib import Path
import argparse, html, os, json
from urllib.parse import quote
from anatomia222 import analyze, c
from sello222 import verify


def render(path, dest):
    verify()
    t, x = c.atlas80.decode(path)
    z = analyze(t, x)
    if not z.get("focused", {}).get("xy"):
        raise ValueError("No hay hipótesis anatómica para visualizar.")
    source = html.escape(quote(os.path.relpath(path.resolve(), dest.resolve().parent)))
    page = Path(__file__).with_name("Revision.in.html").read_text()
    vals = dict(
        start=z["t"],
        shape=z["focused"]["xy"],
        model=z["prior"],
        spread=z["spread"],
        supported=z["accepted"],
    )
    with dest.open("x") as f:
        f.write(
            page.replace("@@SOURCE@@", source).replace("@@VALUES@@", json.dumps(vals))
        )
    print("Visor local creado. Mantén el original en su ubicación.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("salida", type=Path)
    args = p.parse_args()
    render(args.video, args.salida)
