"""Visor sin conexión. Solo contiene trazas y decisiones sintéticas."""

import json

from puntuacion358 import ROOT, read


def load():
    fields = (
        "key",
        "family",
        "seed",
        "T",
        "start",
        "obs_start",
        "limit",
        "light",
        "slot",
        "match",
        "glove",
        "base_t",
        "base_side",
        "revision_t",
        "revision_side",
        "principal_t",
        "principal_side",
        "obs_clock",
        "obs_event",
        "route",
        "obs_optical",
    )
    rows = {}
    for bank in ("Examen", "Replica", "Control", "Transferencia"):
        curves = json.loads((ROOT / (bank + "Curvas358.json")).read_text())
        for r in read(bank + "358R.csv"):
            d = {k: r[k] for k in fields}
            d["bank"] = bank
            d["curves"] = curves.get(r["key"])
            rows.setdefault(r["seed"], []).append(d)
    assert len(rows) == 100 and all(len(v) == 16 for v in rows.values())
    return {
        "hands": rows,
        "codec": json.loads((ROOT / "Compresion358.json").read_text()),
        "original": json.loads((ROOT / "Resultados358.json").read_text()),
        "report": json.loads((ROOT / "Resultados358R.json").read_text()),
    }


if __name__ == "__main__":
    raw = json.dumps(
        load(), allow_nan=False, ensure_ascii=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    page = (ROOT / "panel.html.in").read_text().replace("__DATA__", raw)
    (ROOT / "Capilar358.html").write_text(page)
