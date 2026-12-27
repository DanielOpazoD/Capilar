"""Prueba factorial secundaria. Solo se puntúa después del cierre."""

import torch, csv, numpy as np, sys
from campo102 import CACHE, ROOT, read, write, sha
from motor102 import dataset, run

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score


def evaluate(bank):
    factor = bank == "estres"
    title = "Reto" if factor else "Deriva"
    n = 96 if factor else 48
    conditions = (
        ["limpio", "luz", "movimiento", "ambos"] if factor else ["original", "deriva"]
    )

    out = ROOT / "r107"
    winner = read(out / "Cierre.json")["champion"]
    read(out / "Pares.json")
    rows, a = dataset(bank)
    events, why = run(winner, a)
    for r in rows:
        i = r["idx"]
        r["base"] = r["anchor"]
        r["event"] = events[i] if i is not None else r["origin"]
        r["reason"] = why[i] if i is not None else "sin perfil"
        r["condition"] = conditions[r["slot"] // 2]
    assert len(rows) == n * 2 * len(conditions) and len({r["seed"] for r in rows}) == n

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

    arms = {c: stats([r for r in rows if r["condition"] == c]) for c in conditions}
    pairs = {}
    for r in rows:
        pairs.setdefault(r["seed"], {})[r["slot"]] = r
    stable = {}
    for method in ("base", "event"):
        group = [
            [score(h[j], h[j][method]) for j in range(0, len(conditions) * 2, 2)]
            for h in pairs.values()
        ]
        shared = [g for g in group if all(z["valid"] for z in g)]
        stable[method] = dict(
            allHit=sum(all(z["hit"] for z in g) for g in group),
            allValid=len(shared),
            maxSpan=[float(np.ptp([z["t"] for z in g])) for g in shared],
            anyHit=sum(any(z["hit"] for z in g) for g in group),
        )
    data = dict(winner=winner, arms=arms, globalStats=stats(rows), stable=stable)
    write(out / f"{title}.json", data)
    write(out / f"Lecturas{title}.json", rows)
    with (out / f"{title}.csv").open("w") as f:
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
    print(title, data["globalStats"])


if __name__ == "__main__":
    torch.set_num_threads(1)
    evaluate("estres")
    evaluate("deriva")
