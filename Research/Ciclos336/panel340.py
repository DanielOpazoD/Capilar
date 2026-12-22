"""Montar el informe portátil con datos sintéticos y agregados de calibración."""

import json
from pathlib import Path

from evaluar340 import classify, read, tick

ROOT = Path(__file__).resolve().parent


def build():
    report = json.loads((ROOT / "Resultados340.json").read_text())
    report["pattern"] = json.loads((ROOT / "Patron336.json").read_text())
    report["diagnostic"] = json.loads((ROOT / "Diagnostico340.json").read_text())
    local = []
    for r in read("Tomas340.csv"):
        if not r["T"]:
            continue
        key = (
            r["family"]
            + "_"
            + ("amplificada" if float(r["contrast"]) > 1 else r["camera"])
        )

        def summarize(m, r=r):
            z = classify(r, m)
            info = tick(r, m)
            if not info:
                return ["ausente", "Sin lectura"]
            t, _, side, *_ = info
            desc = (
                "≥8 s"
                if side == 1
                else "Lado incierto"
                if side == 0
                else ("<8 s" if t >= 7.995 else f"{t:.2f} s".replace(".", ","))
            )
            state = (
                "acierto"
                if z.get("joint")
                else "error"
                if z.get("false") or z.get("large") or z.get("under") or z.get("over")
                else "parcial"
            )
            return [state, desc]

        local.append(
            [
                key,
                int(r["seed"]) % 1000,
                round(float(r["T"]), 3),
                summarize("244"),
                summarize("334R"),
                r["screen"],
            ]
        )
    report["points"] = local
    raw = json.dumps(
        report, allow_nan=False, separators=(",", ":"), ensure_ascii=False
    ).replace("<", "\\u003c")
    page = (ROOT / "panel.html.in").read_text().replace("__PAYLOAD__", raw)
    (ROOT / "Capilar340.html").write_text(page)


if __name__ == "__main__":
    build()
