"""Prueba factorial secundaria. Solo se puntúa después del cierre."""

import torch, csv, numpy as np, sys
from evidencia90 import CACHE, ROOT, read, write, sha
from motor90 import dataset, run

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score


def capture():
    import datos
    from unittest.mock import patch

    s = CACHE / "estres"
    for name, h in read(s / "ready.json")["sha256"].items():
        assert sha(s / name) == h
    with (
        patch.object(datos, "CACHE", CACHE),
        patch.object(
            datos, "read", lambda f: {"estres": {"reto": range(4100001, 4100049)}}
        ),
    ):
        datos.baseline("estres")


def evaluate():
    out = ROOT / "r95"
    winner = read(out / "Cierre.json")["champion"]
    read(out / "Pares.json")
    rows, a = dataset("estres")
    events, why = run(winner, a)
    for r in rows:
        i = r["idx"]
        r["base"] = r["anchor"]
        r["event"] = events[i] if i is not None else r["origin"]
        r["reason"] = why[i] if i is not None else "sin perfil"
        r["condition"] = ["limpio", "luz", "movimiento", "ambos"][r["slot"] // 2]
    assert len(rows) == 384 and len({r["seed"] for r in rows}) == 48

    def stats(rr):
        res = {}
        false = {}
        for method in ["origin", "base", "event"]:
            obs = [score(r, r[method]) for r in rr]
            errors = [x["error"] for x in obs if x["valid"]]
            false[method] = {r["key"] for r, x in zip(rr, obs) if x["fp"]}
            res[method] = dict(
                valid=len(errors),
                hit=sum(x["hit"] for x in obs),
                fp=len(false[method]),
                mae=float(np.mean(errors)) if errors else None,
            )
        return dict(
            **res,
            new=sorted(false["event"] - false["base"]),
            newOrigin=sorted(false["event"] - false["origin"]),
        )

    arms = {
        c: stats([r for r in rows if r["condition"] == c])
        for c in ["limpio", "luz", "movimiento", "ambos"]
    }
    pairs = {}
    for r in rows:
        pairs.setdefault(r["seed"], {})[r["slot"]] = r
    stable = {}
    for method in ("base", "event"):
        group = [
            [score(h[j], h[j][method]) for j in (0, 2, 4, 6)] for h in pairs.values()
        ]
        shared = [g for g in group if all(z["valid"] for z in g)]
        stable[method] = dict(
            allHit=sum(all(z["hit"] for z in g) for g in group),
            allValid=len(shared),
            maxSpan=[float(np.ptp([z["t"] for z in g])) for g in shared],
            anyHit=sum(any(z["hit"] for z in g) for g in group),
        )
    data = dict(winner=winner, arms=arms, globalStats=stats(rows), stable=stable)
    write(out / "Reto.json", data)
    write(out / "LecturasReto.json", rows)
    with (out / "Reto.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "mano",
                "condición",
                "clave",
                "T90_real",
                "82B",
                "85",
                "elegido",
                "decisión",
            ]
        )
        for r in rows:
            w.writerow(
                [
                    r["seed"],
                    r["condition"],
                    r["key"],
                    r["T"],
                    *[(r[z] or {}).get("t90") for z in ["origin", "base", "event"]],
                    r["reason"],
                ]
            )
    print(data)


if __name__ == "__main__":
    torch.set_num_threads(3)
    if sys.argv[1] == "capture":
        capture()
    elif sys.argv[1] == "evaluate":
        evaluate()
