"""Sensibilidad posterior emparejada sobre las salidas congeladas de Capilar."""

from pathlib import Path
from collections import defaultdict
import sys
import json
import numpy as np

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "Ciclos168"
sys.path.insert(0, str(LAB / "auditoria"))
from medir import score

N = 100000
SEED = 173172
COSTS = list(range(0, 13))
rng = np.random.default_rng(SEED)


def vector(row, key):
    s = score(row, row[key])
    assert not s["fp"], "Un falso invalida la comparación de utilidad"
    err = s["error"] or 0
    return np.array(
        [row["T"] is not None, s["valid"], s["hit"], err, err >= 1, 0.5 <= err < 1],
        float,
    )


def paired(bank):
    rows = json.loads((LAB / "r173" / f"Lecturas{bank}.json").read_text())
    hands = defaultdict(lambda: np.zeros((2, 6)))
    for r in rows:
        hands[r["seed"]] += np.stack([vector(r, k) for k in ("prior166", "event")])
    h = np.stack(list(hands.values()))
    assert np.all(h[:, 0, 0] == h[0, 0, 0]) and np.array_equal(h[:, 0, 0], h[:, 1, 0])
    # La misma mano conserva su peso entre versiones, controles y variantes ópticas.
    draws = np.empty((N, 2, 6))
    for i in range(0, N, 2000):
        w = rng.dirichlet(np.ones(len(h)), size=2000) * len(h)
        draws[i : i + 2000] = (w @ h.reshape(len(h), 12)).reshape(-1, 2, 6)
    return set(hands), h.sum(axis=0), draws


def measures(x):
    total, valid, hits, err, big, mod = np.moveaxis(x, -1, 0)
    return dict(
        cobertura=100 * valid / total,
        aciertos=100 * hits / total,
        precision=100 * hits / valid,
        mae=err / valid,
        grandes=100 * big / total,
    )


def delta(x):
    return x[..., 1] - x[..., 0]


def stats(diff, d):
    return dict(
        observado=float(d),
        media=float(diff.mean()),
        intervalo=np.quantile(diff, [0.025, 0.975]).tolist(),
        sube=float((diff > 0).mean()),
        baja=float((diff < 0).mean()),
    )


def summary(raw, draws):
    obs = measures(raw)
    m = measures(draws)
    assert np.isfinite(np.array(list(m.values()))).all()
    out = {k: stats(delta(v), delta(obs[k])) for k, v in m.items()}

    def utility(a, c):
        total, valid, hits, err, big, mod = np.moveaxis(a, -1, 0)
        return 100 * (hits - c * big - mod) / total

    out["valor"] = [
        stats(delta(utility(draws, c)), delta(utility(raw, c))) for c in COSTS
    ]
    out["conteos"] = raw.tolist()
    out["mas_aciertos_menor_mae"] = float(
        ((delta(m["aciertos"]) > 0) & (delta(m["mae"]) < 0)).mean()
    )
    return out


seen = set()
results = {}
a, b = 0, 0
for name, bank in [("Principal", ""), ("Deriva", "Deriva"), ("Lentos", "Estres")]:
    ids, raw, draws = paired(bank)
    assert not ids & seen
    seen.update(ids)
    results[name] = summary(raw, draws)
    a += raw
    b += draws
assert len(seen) == 240 and np.array_equal(
    a[:, [0, 1, 2, 4, 5]], [[864, 165, 147, 2, 16], [864, 170, 151, 3, 16]]
)
results = {"Total": summary(a, b), **results}
assert abs(results["Total"]["valor"][4]["observado"]) < 1e-10
doc = dict(
    n=N,
    semilla=SEED,
    columnas=[
        "recuperaciones",
        "cifras",
        "aciertos",
        "suma_error_s",
        "errores_grandes",
        "errores_intermedios",
    ],
    costes=COSTS,
    bancos=results,
)
data = json.dumps(doc, ensure_ascii=False, allow_nan=False, indent=1)
(HERE / "resultados.json").write_text(data + "\n")
if (HERE / "plantilla.html").exists():
    (HERE / "Decisiones.html").write_text(
        (HERE / "plantilla.html").read_text().replace("DATOS_AQUI", data)
    )
for k, s in results.items():
    print(
        k,
        {v: round(s[v]["sube"], 4) for v in measures(a)},
        round(s["mas_aciertos_menor_mae"], 4),
    )
    print([round(j["sube"], 3) for j in s["valor"]])
