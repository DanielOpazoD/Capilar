"""Un panel sin servicios externos con las 64 manos y tres codificaciones."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(k):
    return json.loads((ROOT / (k + ".json")).read_text())


def row(r):
    q = {}
    if "forecast" in r:
        q["color"] = [round(1 - v, 6) for v in r["optical"]]
        c = 0
        q["prob"] = []
        for j in range(38):
            c += sum(a[j] for a in r["forecast"]) / 4
            q["prob"].append(round(c, 6))
    return dict(
        q=q,
        T=r["T"],
        date=(r["214"] or {}).get("t90"),
        crf=r["crf"],
        weights=r.get("weights"),
    )


def main():
    r = read("Resultado")
    d = {
        k: r[k]
        for k in [
            "sets",
            "criteria",
            "promote",
            "groups",
            "timing",
            "clocks",
            "matched",
        ]
    }
    d["pictures"] = {
        k: [row(v) for v in rows] for k, rows in read("Compresion").items()
    }
    d["audit"] = read("frontera/Integridad")
    d["instant"] = [
        {k: s[k] for k in ["T", "tissue", "arm", "law", "k0", "copies"]}
        for s in read("frontera/Escenas")
    ]
    text = (
        (ROOT / "Panel.in.html")
        .read_text()
        .replace("__DATA__", json.dumps(d, separators=(",", ":"), allow_nan=False))
    )
    (ROOT / "Panel.html").write_text(text)


if __name__ == "__main__":
    main()
