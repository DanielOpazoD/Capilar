"""Cuánto margen queda para corregir únicamente la cifra, sin revisar el lado elegido."""

import json
from collections import Counter
from evaluar490 import ARCHIVE
from metricas490 import band, mark
from verificar490 import build, MODELS
from rutas490 import HERE


def counts(rows, k):
    out = Counter()
    spec = []
    for r in rows:
        q = r[k]
        a = mark(r, q)
        if not band(r):
            continue
        out["n"] += 1
        out["emitted"] += a["emitted"]
        if a["fp"]:
            out["early"] += 1
        elif a["abstain"]:
            out["abstain"] += 1
        elif a["useful"]:
            out["useful"] += 1
        elif a["point"]:
            out["miss"] += 1
            out["repair300"] += int(a["error"] < 0.8 - 1e-9)
            out["repair600"] += int(a["error"] < 1.1 - 1e-9)
        elif a["wrong"]:
            out["wrong"] += 1
            out["truthClose"] += int(abs(r["T"] - 8) <= 0.2 + 1e-7)
            if q["side"] == 1:
                out["reportedLong"] += 1
            else:
                out["reportedShort"] += 1
                out["wrongButClose"] += int(abs(q["t"] - r["T"]) < 0.5 - 1e-9)
            spec.append(dict(key=r["key"], T=r["T"], reader=q))
    assert out["n"] == sum(
        out[t] for t in ["useful", "abstain", "wrong", "miss", "early"]
    )
    out["maxFixed"] = out["useful"] + out["miss"]
    out["max300"] = out["useful"] + out["repair300"]
    out["max600"] = out["useful"] + out["repair600"]
    return dict(counts=dict(out), errors=spec)


def table(rows):
    band_seeds = {r["seed"] for r in rows if band(r)}
    return dict(
        hands=len(band_seeds),
        methods={k: counts(rows, k) for k in MODELS},
        controls={
            k: dict(
                total=sum(bool(mark(r, r[k])["fp"]) for r in rows if not r["T"]),
                hands=len({r["seed"] for r in rows if not r["T"] and r[k]}),
                cases=[
                    dict(
                        key=r["key"],
                        seed=r["seed"],
                        crf=r["crf"],
                        case=r["case"],
                        limit=r["limit"],
                        out=r[k],
                    )
                    for r in rows
                    if not r["T"] and r[k]
                ],
            )
            for k in MODELS
        },
    )


if __name__ == "__main__":
    rows = build(list(map(json.loads, ARCHIVE.read_text().splitlines())))
    data = {
        "conjunto": table(rows),
        "confirmacion": table([r for r in rows if r["tag"] != "examen"]),
    }
    for tag, d in data.items():
        print(tag, d["methods"]["478R"]["counts"])
    (HERE / "Limites490.json").write_text(
        json.dumps(data, allow_nan=False, indent=2) + "\n"
    )
