"""Comparación por archivo y por familia. La abstención permanece en los denominadores."""

import csv
import json
from collections import Counter

import numpy as np

from cerrar573 import SETS, seal
from criterio573 import criteria as initial
from criterio574 import criteria
from inferir573 import digest, stats
from observacion570 import HERE, WORK
from replica574 import commitment

banks = SETS + ["replica", "adversa", "nativa", "luz"]


def read(name):
    labels = json.loads((WORK / f"{name}_y.json").read_text())
    with np.load(WORK / f"{name}_x.npz") as stream:
        x = stream["x"]
    with np.load(WORK / f"{name}_salidas.npz") as file:
        out = dict(file)
    assert len(labels) == len(x) == len(out["inercial"])
    if "frozen" in out:
        assert np.array_equal(
            out["frozen"], criteria(x, out["inercial"])["candidate"], equal_nan=True
        )
    return labels, x, out


def describe(est, t, pend, old):
    pos = t > 0
    neg = ~pos & ~pend
    slow = t >= 6
    seen = np.isfinite(est)
    accurate = seen & pos & (abs(est - t) < 0.5)
    error = abs(est[seen & pos] - t[seen & pos])
    bad = pos & seen & ~accurate
    return {
        "llegadas": int(pos.sum()),
        "cifras": int((pos & seen).sum()),
        "aciertos": int(accurate.sum()),
        "cobertura": round(float(accurate.sum()) / max(1, int(pos.sum())), 5),
        "mae": round(float(error.mean()), 5) if len(error) else None,
        "sesgo": round(float((est - t)[seen & pos].mean()), 5) if len(error) else None,
        "fuera": int(bad.sum()),
        "nuevos_fuera": int((bad & ~(np.isfinite(old) & (abs(old - t) >= 0.5))).sum()),
        "lentos": int(slow.sum()),
        "utiles_lentos": int((slow & accurate).sum()),
        "entre75y8": int((t >= 7.5).sum()),
        "utiles75": int(((t >= 7.5) & accurate).sum()),
        "controles": int(neg.sum()),
        "falsos": int((seen & neg).sum()),
        "falsos_nuevos": int((seen & neg & ~np.isfinite(old)).sum()),
        "pendientes": int(pend.sum()),
        "anticipaciones": int((seen & pend).sum()),
        "anticipaciones_nuevas": int((seen & pend & ~np.isfinite(old)).sum()),
    }


def paired(est, t, base, group):
    # Bootstrap de diferencias de cobertura útil por familia. Se conservan juntas las tomas hermanas.
    def ok(a):
        return (abs(a - t) < 0.5) & (t > 0)

    families, ix = np.unique(group, return_inverse=True)
    gain = np.bincount(ix, weights=ok(est).astype(float) - ok(base))
    den = np.bincount(ix, weights=(t > 0).astype(float))
    j = np.random.default_rng(574061).integers(0, len(gain), size=(4000, len(gain)))
    delta = gain[j].sum(1) / den[j].sum(1)
    return {
        "ganados": int((ok(est) & ~ok(base)).sum()),
        "perdidos": int((~ok(est) & ok(base)).sum()),
        "cambio_pp": round(float(100 * gain.sum() / den.sum()), 3),
        "rango95_pp": np.round(np.quantile(delta, [0.025, 0.975]) * 100, 3).tolist(),
        "familias": len(families),
        "familias_con_falso": len(np.unique(group[(t == 0) & np.isfinite(est)])),
    }


def numbers(a):
    return round(float(a), 6) if np.isfinite(a) else None


def evaluate(name):
    rows, x, Z = read(name)
    t = np.array([r["verdad"] or 0.0 for r in rows])
    k = np.asarray([r["caso"] for r in rows])
    family = np.asarray([r["grupo"] for r in rows])
    light = np.array([r.get("luz", False) for r in rows])
    old = np.asarray([r["previo"] for r in rows], float)
    p = Z["inercial"]
    a = initial(x, p)
    b = criteria(x, p)
    current = a if name in SETS else b
    pred = {
        "568": old,
        "red": np.where(a["loose"], a["internal"], np.nan),
        "573": a["candidate"],
        "574": b["candidate"],
    }
    # La longitud fija de las cadenas de NumPy recortó este rótulo en la versión sellada.
    # Se restaura el texto para el informe y se conservan todas las decisiones.
    labels = [
        str(v)
        if not v.startswith("giro sin beneficio")
        else "giro sin beneficio en reposo"
        for v in current["reason"]
    ]
    verdict = current["candidate"]
    r = {
        "metodos": {j: describe(v, t, k == "pendiente", old) for j, v in pred.items()},
        "principal": "573" if name in SETS else "574",
        "pareada": paired(verdict, t, old, family),
        "motivo_llegadas": Counter(np.array(labels)[t > 0].tolist()),
        "archivos": len(rows),
        "fallos_sensor": Counter(ri["fallo"] for ri in rows if "fallo" in ri),
        "falsos_por_tipo": Counter(
            k[np.isfinite(verdict) & (k != "pendiente") & (t == 0)].tolist()
        ),
    }
    if "luz" in rows[0]:
        r["luz"] = {}
        for use, title in [(False, "ambiente"), (True, "continua")]:
            m = light == use
            if m.any():
                r["luz"][title] = describe(
                    verdict[m], t[m], k[m] == "pendiente", old[m]
                )
                r["luz"][title]["completos"] = int(np.isfinite(x[m]).all((1, 2)).sum())
        r["reaparicion_igual_a_retirada"] = sum(
            v.get("reaparicionUS") == 4000000 for v in rows
        )
    else:
        r["ablacion"] = {}
        for j, o in Z.items():
            if j == "frozen":
                continue
            rank, time, _, _, _ = stats(o)
            perf = {}
            for category in [
                "aditiva",
                "giro",
                "mixta",
                "detenida",
                "extendida",
                "nula",
                "pendiente",
            ]:
                diff = rank[t > 0] - rank[k == category]
                perf[category] = {
                    "mejor": int((diff > 1e-6).sum()),
                    "igual": int((abs(diff) <= 1e-6).sum()),
                    "peor": int((diff < -1e-6).sum()),
                }
            r["ablacion"][j] = {
                "mae_forzado": numbers(abs(time[t > 0] - t[t > 0]).mean()),
                "pares": perf,
            }
            if j in ("sin_giro", "ajeno", "sin_textura"):
                q = np.load(WORK / f"{name}_x.npz")
                alter = (
                    q["empty" if j == "sin_giro" else "swap"]
                    if j != "sin_textura"
                    else x.copy()
                )
                if j == "sin_textura":
                    alter[:, :, 40:46] = 0
                c = initial(alter, o)
                r["ablacion"][j]["decision573"] = describe(
                    c["candidate"], t, k == "pendiente", old
                )
                q.close()
    records = []
    for i, row in enumerate(rows):
        records.append(
            {
                "banco": name,
                "id": row["id"],
                "grupo": row["grupo"],
                "condicion": row["caso"],
                "luz": row.get("luz"),
                "referencia": row["verdad"],
                "estimado568": numbers(old[i]),
                "soloRed": numbers(pred["red"][i]),
                "candidato573": numbers(pred["573"][i]),
                "candidato574": numbers(pred["574"][i]),
                "criterioPrincipal": r["principal"],
                "motivo": labels[i],
                "sensor": row.get("fallo"),
                "error_abs": numbers(abs(verdict[i] - t[i])) if t[i] > 0 else None,
                "acierto": int(np.isfinite(verdict[i]) and abs(verdict[i] - t[i]) < 0.5)
                if t[i] > 0
                else None,
                "falso": int(np.isfinite(verdict[i]))
                if t[i] == 0 and k[i] != "pendiente"
                else None,
                "anticipacion": int(np.isfinite(verdict[i]))
                if k[i] == "pendiente"
                else None,
            }
        )
    return r, records


if __name__ == "__main__":
    assert seal() == json.loads((HERE / "Sello573.json").read_text())
    assert json.loads(json.dumps(commitment())) == json.loads(
        (HERE / "Sello574.json").read_text()
    )
    data = {}
    records = []
    for name in banks:
        data[name], batch = evaluate(name)
        records.extend(batch)
        r = data[name]
        print(name, flush=True)
        for j in ("568", r["principal"]):
            a = r["metodos"][j]
            print(
                j,
                "acierto",
                a["aciertos"],
                a["cifras"],
                a["llegadas"],
                a["mae"],
                "lentos",
                a["utiles_lentos"],
                "fp",
                a["falsos"],
                a["controles"],
                "ant",
                a["anticipaciones"],
            )
        print(r["pareada"], r["falsos_por_tipo"])
    (HERE / "Resultados574.json").write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    with (HERE / "Decisiones574.csv").open("w", newline="") as file:
        w = csv.DictWriter(file, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    (HERE / "Recibos574.json").write_text(
        json.dumps(
            {
                b: {
                    suffix: digest(WORK / f"{b}_{suffix}")
                    for suffix in ["x.npz", "y.json", "salidas.npz"]
                }
                for b in banks
            },
            indent=2,
        )
        + "\n"
    )
