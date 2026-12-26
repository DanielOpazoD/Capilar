"""Comparación contra 607 con diferencias pareadas por familia, estratificadas por serie.

Desde Ciclos608 con entorno.sh cargado. Cada <serie>_<modelo>.npy contiene una
cifra por señal, en el orden original de las capturas, con NaN para abstención.
Los errores en las llegadas y las falsas cifras en controles se cuentan aparte.
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
from medicion601 import report

from generar612 import BANKS, WORK

RANGES = {
    "todas": (0, np.inf),
    "rapidas": (0, 3),
    "medias": (3, 6),
    "lentas": (6, np.inf),
    "limite": (7.5, np.inf),
}


def _masks(rows):
    y = np.array([r["verdad"] or 0 for r in rows], float)
    cases = np.array([r["caso"] for r in rows])
    pos = y > 0
    if not np.array_equal(pos, cases == "llega"):
        raise ValueError("Incoherencia entre clase y referencia")
    late = cases == "pendiente"
    return y, cases, pos, ~(pos | late), late


def _common(ax, y, d, b, mask):
    both = mask & np.isfinite(d) & np.isfinite(b)
    ax["comun"] = int(both.sum())
    for suffix, pred in (("", d), ("607", b)):
        error = pred[both] - y[both]
        ax["maeComun" + suffix] = float(abs(error).mean()) if error.size else None
        ax["sesgoComun" + suffix] = float(error.mean()) if error.size else None


def stats(rows, d, b):
    d, b = np.asarray(d, float), np.asarray(b, float)
    y, cases, pos, neg, late = _masks(rows)
    if d.shape != y.shape or b.shape != y.shape:
        raise ValueError("Se perdieron señales")
    out = report(rows, d)
    new, old = np.isfinite(d), np.isfinite(b)
    out.update(
        familias=len({r["grupo"] for r in rows}),
        secuencias=len(rows),
        rechazosEntrada=sum(bool(r.get("fallo")) for r in rows),
        fpNuevo=int((neg & new & ~old).sum()),
        fpEvitado=int((neg & ~new & old).sum()),
        anticipaNueva=int((late & new & ~old).sum()),
        anticipaEvitada=int((late & ~new & old).sum()),
        causas=dict(Counter(cases[neg & new])),
        nuevas=dict(Counter(cases[neg & new & ~old])),
        evitadas=dict(Counter(cases[neg & ~new & old])),
    )
    _common(out, y, d, b, pos)
    for key, t in out["tramos"].items():
        lo, hi = RANGES[key]
        mask = pos & (y >= lo) & (y < hi)
        _common(t, y, d, b, mask)
        t["cobertura"] = 100 * t["cifras"] / t["n"] if t["n"] else None
        t["aciertoPct"] = 100 * t["estricto"] / t["n"] if t["n"] else None
        t["ganadas"] = int((mask & new & ~old).sum())
        t["perdidas"] = int((mask & ~new & old).sum())
    t = out["tramos"]["todas"]
    net = 2 * t["estricto"] - t["cifras"]
    out["bruto"] = net - 2 * (out["fp"] + out["anticipa"])
    for w in (1, 2, 4):
        out["u" + str(w)] = (
            100
            * (
                net / t["n"]
                - w * (out["fp"] / out["controles"] + out["anticipa"] / out["tardios"])
            )
            if t["n"] and out["controles"] and out["tardios"]
            else None
        )
    return out


def paired(rows, d, b, repetitions=2000):
    """Réplica completa de familias dentro de cada óptica, conservando sus tamaños."""
    y, _, pos, neg, late = _masks(rows)
    group, index = np.unique([r["grupo"] for r in rows], return_inverse=True)
    strata = {}
    for r in rows:
        bank = r.get("serie", "")
        if strata.setdefault(r["grupo"], bank) != bank:
            raise ValueError("Familia repetida en dos bancos")
    banks = np.array([strata[g] for g in group])
    strata_ix = [np.flatnonzero(banks == k) for k in np.unique(banks)]
    new, old = np.isfinite(d), np.isfinite(b)
    both = pos & new & old
    delta = new.astype(int) - old
    hits = (abs(d - y) < 0.5).astype(int) - (abs(b - y) < 0.5)
    err = np.where(both, abs(d - y) - abs(b - y), 0)
    bias = np.where(both, d - b, 0)
    cols = [neg, late, delta * neg, delta * late]
    names = ["fp", "anticipa", "u2"]
    for k, (lo, hi) in RANGES.items():
        mask = pos & (y >= lo) & (y < hi)
        cols.extend(
            [mask, mask * both, hits * mask, delta * mask, err * mask, bias * mask]
        )
        names.extend(
            [
                a + ("" if k == "todas" else "_" + k)
                for a in ("aciertos", "cifras", "maeComun", "sesgoComun")
            ]
        )
    families = np.column_stack([np.bincount(index, weights=x) for x in cols])

    def ratio(a, n):
        return np.divide(a, n, out=np.full_like(a, np.nan), where=n > 0)

    def metrics(z):
        neg_n, late_n, f, l = z[:, :4].T
        fp, early = 100 * ratio(f, neg_n), 100 * ratio(l, late_n)
        out = []
        for j in range(4, z.shape[1], 6):
            n, common, h, e, mae, s = z[:, j : j + 6].T
            out.extend(
                [
                    100 * ratio(h, n),
                    100 * ratio(e, n),
                    ratio(mae, common),
                    ratio(s, common),
                ]
            )
        return np.column_stack(
            [fp, early, 2 * out[0] - out[1] - 2 * (fp + early), *out]
        )

    rng = np.random.default_rng(612)
    batches = []
    for offset in range(0, repetitions, 100):
        n = min(100, repetitions - offset)
        weights = np.zeros((n, len(group)), float)
        for ids in strata_ix:
            sample = rng.integers(len(ids), size=(n, len(ids)))
            offsets = sample + np.arange(n)[:, None] * len(ids)
            weights[:, ids] = np.bincount(
                offsets.ravel(), minlength=n * len(ids)
            ).reshape(n, -1)
        batches.append(metrics(weights @ families))
    draws = np.vstack(batches)
    diff = metrics(families.sum(0, keepdims=True))[0]
    summary = {}
    for i, key in enumerate(names):
        # Un intervalo con muy pocas familias comunes da una precisión engañosa.
        if i >= 3:
            count_col = 4 + ((i - 3) // 4) * 6 + int((i - 3) % 4 >= 2)
            if np.count_nonzero(families[:, count_col]) < 20:
                continue
        if np.isfinite(diff[i]):
            summary[key] = [
                float(diff[i]),
                *np.nanquantile(draws[:, i], [0.025, 0.975]).tolist(),
            ]
    return summary


def verify(rows, d):
    """Exige una sola respuesta por señal. Una copia exacta obliga a la misma decisión."""
    if d.shape != (len(rows),) or np.isinf(d).any() or np.any((d <= 0) | (d > 8)):
        raise ValueError("Se requiere un T90 entre 0 y 8 s o NaN en cada fila")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Identificador duplicado")
    original = {}
    for r, v in zip(rows, d, strict=True):
        if r.get("fallo") and np.isfinite(v):
            raise ValueError("Se emitió una cifra en una captura rechazada")
        if r.get("variante", r["caso"]) == "llega":
            original[r["grupo"]] = v
    for r, v in zip(rows, d, strict=True):
        if r["caso"] == "copia" and not np.isclose(
            original[r["grupo"]], v, atol=0.0002, rtol=0, equal_nan=True
        ):
            raise ValueError("Predicciones distintas sobre observaciones idénticas")


def load(work, bank, model, plan=BANKS):
    rows = json.loads((work / (bank + ".json")).read_bytes())
    start, count, kind = plan[bank]
    groups = Counter(r["grupo"] for r in rows)
    size = count * 12 + count // 4 if kind == "swift" else count * 8
    if len(rows) != size or set(groups) != set(range(start, start + count)):
        raise ValueError("No coincide con la reserva de familias")
    if kind == "swift":
        if (
            set(groups.values()) != {12, 13}
            or len({(r["grupo"], r["variante"]) for r in rows}) != size
        ):
            raise ValueError("Perfiles Swift incompletos")
    elif any(
        r["id"] != f"{start + i // 8}.{i % 8}" or r["grupo"] != start + i // 8
        for i, r in enumerate(rows)
    ):
        raise ValueError("Filas de referencia fuera de orden")
    for r in rows:
        r["serie"] = bank
    with np.load(work / (bank + "_607.npz")) as a:
        b = a["d"].astype(float)
    d = np.load(work / (bank + "_" + model + ".npy")).astype(float)
    for v in (b, d):
        verify(rows, v)
    return rows, d, b


def compare(rows, d, b, model):
    base, candidate = stats(rows, b, b), stats(rows, d, b)
    if (
        candidate["fp"] - base["fp"] != candidate["fpNuevo"] - candidate["fpEvitado"]
        or candidate["anticipa"] - base["anticipa"]
        != candidate["anticipaNueva"] - candidate["anticipaEvitada"]
    ):
        raise ValueError("Recuentos discordantes")
    return {
        "modelos": {"607": base, model: candidate},
        "diferencias": {"607": paired(rows, d, b)},
        "sinNuevas": candidate["fpNuevo"] == candidate["anticipaNueva"] == 0,
    }


def write(work, model, banks, plan=BANKS):
    series = {bank: load(work, bank, model, plan) for bank in banks}
    rows = [r for part in series.values() for r in part[0]]
    d, b = (np.concatenate([p[j] for p in series.values()]) for j in (1, 2))
    verify(rows, b)
    verify(rows, d)
    results = {k: compare(*v, model) for k, v in series.items()}
    results["total"] = compare(rows, d, b, model)
    results["total"]["series"] = list(banks)
    results["total"]["completa"] = set(banks) == set(plan)
    (work / f"Resultados{model}.json").write_text(
        json.dumps(results, allow_nan=False, indent=2) + "\n"
    )
    with (work / f"Resumen{model}.csv").open("w", newline="") as f:
        w = None
        for k, series_data in results.items():
            for m, r in series_data["modelos"].items():
                for tramo, t in r["tramos"].items():
                    row = dict(serie=k, lector=m, tramo=tramo, **t)
                    for a, v in r.items():
                        if not isinstance(v, dict) and a not in row:
                            row[a] = v if tramo == "todas" else None
                    if w is None:
                        w = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                        w.writeheader()
                    w.writerow(row)
                t = r["tramos"]["todas"]
                print(
                    k,
                    m,
                    t["cifras"],
                    t["estricto"],
                    t["mae"],
                    r["fp"],
                    r["fpNuevo"],
                    r["fpEvitado"],
                    r["anticipa"],
                    r["anticipaNueva"],
                )
    with (work / f"Predicciones{model}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "id",
                "grupo",
                "caso",
                "t90",
                "tardio",
                "607",
                model,
                "cambioEnControles",
            ]
        )
        for r, t, u in zip(rows, b, d, strict=True):
            change = ""
            if r["caso"] != "llega" and np.isfinite(t) != np.isfinite(u):
                change = ("anticipa" if r["caso"] == "pendiente" else "fp") + (
                    "Nueva" if np.isfinite(u) else "Evitada"
                )
            w.writerow(
                [
                    r["serie"],
                    r["id"],
                    r["grupo"],
                    r["caso"],
                    r["verdad"],
                    r.get("tardio"),
                    t if np.isfinite(t) else None,
                    u if np.isfinite(u) else None,
                    change,
                ]
            )
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--modelo", default="612")
    cli.add_argument("--directorio", type=Path, default=WORK)
    cli.add_argument(
        "--sin-swift",
        action="store_true",
        help="Réplica parcial sin el ensayo de cuadros",
    )
    args = cli.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.modelo) or args.modelo == "607":
        cli.error("Elegir un candidato distinto de 607")
    write(
        args.directorio,
        args.modelo,
        [k for k in BANKS if not args.sin_swift or k != "swift612"],
    )


if __name__ == "__main__":
    main()
