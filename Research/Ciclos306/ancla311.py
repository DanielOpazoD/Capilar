"""Experimento retrospectivo, fuera de la decisión. Intercambio factorial del reposo y el tramo posterior."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "Intercambio311.csv"
VIEWS = ("quieto", "movil", "reposoFijo", "soloReposoMovil")
FIELDS = ("prob", "clock", "deficit", "bound")


def compute(k, only=None):
    from atlas181 import detail
    from datos186 import transform

    from archivo311 import DEST, inputs_for
    from sello310 import verify
    from senales308 import evidence

    verify()
    a, raw, path = inputs_for(k)
    rows = json.loads((DEST / (k + ".json")).read_text())
    ids = {
        r["key"]: r["index"] for r in json.loads(path.with_suffix(".json").read_text())
    }
    paired = {(r["seed"], r["slot"]): r for r in rows}
    assert len(paired) == 768
    cases = []
    for r in rows:
        if only is not None and r["seed"] != only:
            continue
        if r["slot"] >= 4:
            continue
        m = paired[(r["seed"], r["slot"] + 4)]
        assert r["T"] == m["T"] and (r["arm"], m["arm"]) in [
            ("limpio", "movimiento"),
            ("luz", "ambos"),
        ]
        if r.get("prob") is not None and m.get("prob") is not None:
            cases.append((r, m))
    index = [[ids[r["key"]] for r in pair] for pair in cases]
    x, y = raw[np.asarray(index).T]
    out = [
        {
            "seed": r["seed"],
            "key": r["key"],
            "other": m["key"],
            "T": r["T"],
            "scene": r["arm"],
        }
        for r, m in cases
    ]
    for j, view in enumerate(VIEWS):
        v = (
            x,
            y,
            np.concatenate((x[:, :1], y[:, 1:]), 1),
            np.concatenate((y[:, :1], x[:, 1:]), 1),
        )[j]
        profile = np.concatenate(
            [transform(detail(v[i : i + 48])) for i in range(0, len(v), 48)]
        )
        if j < 2:
            np.testing.assert_allclose(
                profile, a["profile"][np.array(index)[:, j]], atol=1e-5
            )
        obs = evidence(profile, v)
        for field in FIELDS:
            if j < 2:
                np.testing.assert_allclose(
                    obs[field], [pair[j][field] for pair in cases], atol=2e-5
                )
            for item, n in zip(out, obs[field], strict=True):
                item[view + "_" + field] = float(n)
    verify()
    return out


def summary():
    if "--exportar" in sys.argv:
        rows = compute("examen") + compute("confirmacion")
        with TABLE.open("w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    if "--fallo" in sys.argv or "--exportar" in sys.argv:
        # Aislar después del examen los cuatro pares de la mano que originó la alarma.
        case = compute("frontera", only=26306031)
        assert len(case) == 4
        (ROOT / "Frontera311.json").write_text(
            json.dumps(case, indent=2, allow_nan=False) + "\n"
        )
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    t = np.array([float(r["T"]) if r["T"] else np.nan for r in rows])
    pos = np.isfinite(t)
    assert len({r["key"] for r in rows}) == len(rows)

    def feature(v, k):
        return np.array([float(r[v + "_" + k]) for r in rows])

    base = feature("quieto", "prob")
    mov = feature("movil", "prob")
    out = {
        "total": 768,
        "pairs": len(rows),
        "positive": int(pos.sum()),
        "hands": len({r["seed"] for r in rows}),
    }
    for v in VIEWS:
        prob = feature(v, "prob")
        dt = abs(feature(v, "clock")[pos] - t[pos])
        change = abs(prob - base)
        out[v] = {
            "drift": float(change.mean()),
            "closer": int((change < abs(mov - base)).sum()),
            "farther": int((change > abs(mov - base)).sum()),
            "P90": float(np.quantile(change, 0.90)),
            "highNeg": int((prob[~pos] > 0.95).sum()),
            "highPos": int((prob[pos] > 0.95).sum()),
            "mae": float(dt.mean()),
            "hits": int((dt < 0.5).sum()),
            "residualShift": float(
                abs(feature(v, "deficit") - feature("quieto", "deficit")).mean()
            ),
        }
    # Reponderar manos enteras para no tratar los dos tipos de iluminación como independientes.
    differences = abs(feature("reposoFijo", "clock") - t) - abs(
        feature("movil", "clock") - t
    )
    groups = np.array([r["seed"] for r in rows])
    summary_by_bank = {}
    for bank in ["261", "262", "26"]:
        use = np.char.startswith(groups, bank)
        keep = use & pos
        seeds, ids = np.unique(groups[keep], return_inverse=True)
        values = np.column_stack(
            [np.bincount(ids, weights=differences[keep]), np.bincount(ids)]
        )
        total = (
            np.random.default_rng(311).dirichlet(np.ones(len(seeds)), 15000) @ values
        )
        summary_by_bank[bank] = {
            "handsPositive": len(seeds),
            "pairsPositive": int(keep.sum()),
            "pairsControl": int((use & ~pos).sum()),
            "delta": float(differences[keep].mean()),
            "range": np.quantile(total[:, 0] / total[:, 1], [0.025, 0.975]).tolist(),
            "byView": {
                v: {
                    "mae": float(abs(feature(v, "clock")[keep] - t[keep]).mean()),
                    "highNeg": int((feature(v, "prob")[use & ~pos] > 0.95).sum()),
                }
                for v in VIEWS
            },
        }
    out["paired"] = summary_by_bank
    print(summary_by_bank["26"])
    (ROOT / "Intercambio311.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    summary()
