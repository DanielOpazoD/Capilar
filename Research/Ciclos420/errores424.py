"""Examinar, una vez abierto el examen, si la alarma distingue los dos desenlaces."""

import csv
from collections import Counter

from metricas424 import HERE, read


def analyze(rows):
    def scene(r):
        return tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))

    positive = {scene(r): r for r in rows if r["case"] == "llega"}
    assert len(positive) == 384
    for r in rows:
        if not r["stats"]["final"].get("fp"):
            continue
        assert r["case"] == "detenida"
        twin = positive[scene(r)]
        alt = positive[(*scene(r)[:-1], "28" if r["crf"] == "18" else "18")]
        assert twin["T"] == alt["T"]
        s = twin["stats"]["final"]
        out = {
            "control": r["key"],
            "mano": r["seed"],
            "limite": r["limit"],
            "crf": r["crf"],
            "nueva376": int(not r["stats"]["anterior"].get("fp")),
            "nueva418": int(not r["stats"]["prev418"].get("fp")),
            "recuperacion": twin["key"],
            "T": twin["T"],
            "cifra_control": r["final_t"],
            "cifra_recuperacion": twin["final_t"],
            "respuesta": int(bool(s)),
            "util": s.get("useful", 0),
            "otro_crf_util": alt["stats"]["final"].get("useful", 0),
        }
        for k in ("conjunto_event", "conjunto_zoneVote", "shared423", "rival"):
            out["margen_" + k] = float(twin[k]) - float(r[k])
        yield out


if __name__ == "__main__":
    pairs = list(analyze(read()))
    with (HERE / "Errores424.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)
    print(len(pairs), len({r["mano"] for r in pairs}))
    print(
        Counter(
            {
                k: sum(p[k] > 1e-5 for p in pairs)
                for k in pairs[0]
                if k.startswith("margen") or k in ("respuesta", "util", "otro_crf_util")
            }
        )
    )
