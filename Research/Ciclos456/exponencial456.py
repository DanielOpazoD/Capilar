"""Reconstrucción independiente de un ajuste exponencial. Solo desarrollo sintético 454."""

import json
from collections import Counter
from statistics import mean, median

import numpy as np

from extraer456 import HERE, WORK, development
from percepcion457 import CUTS, at_level


def clock(tau, percent):
    if not np.isfinite(tau) or tau <= 0 or not 0 < percent < 100:
        raise ValueError("Constante o porcentaje no válido")
    return float(-tau * np.log1p(-percent / 100))


def fit(t, y):
    # y(t)=reposo−amplitud*exp(−t/tau). Para cada tau el problema es lineal.
    # El perfil completo se busca en una cuadrícula logarítmica antes de refinar.
    from scipy.optimize import minimize_scalar

    t, y = np.asarray(t, float), np.asarray(y, float)
    if (
        t.ndim != 1
        or t.shape != y.shape
        or len(t) < 24
        or not np.isfinite(t).all()
        or not np.isfinite(y).all()
        or t[0] < 0
        or (np.diff(t) <= 0).any()
    ):
        raise ValueError("Se requiere una serie temporal ordenada y finita")
    z = y - y.mean()
    yy = float(z @ z)
    if np.ptp(y) < 1e-6:
        return None

    def errors(tau):
        e = np.exp(-t / tau)
        de = e - e.mean()
        amp = float(-z @ de / max(1e-15, de @ de))
        residual = z + amp * de
        return float(residual @ residual), amp, float(y.mean() + amp * e.mean())

    grid = np.geomspace(0.10, 20, 91)
    i = int(np.argmin([errors(v)[0] for v in grid]))
    if i in (0, len(grid) - 1):
        return None
    opt = minimize_scalar(
        lambda v: errors(v)[0],
        bounds=(grid[i - 1], grid[i + 1]),
        method="bounded",
        options={"xatol": 1e-8},
    )
    if not opt.success:
        return None
    err, amp, top = errors(opt.x)
    return {"amplitude": amp, "top": top, "r2": 1 - err / yy, "tau": float(opt.x)}


def plateau(t, y, span=1.0):
    # Sensibilidad a nuestra definición explícita del 1 % en niveles de rojo.
    m = t >= t[-1] - span - 1e-8
    return bool(m.sum() >= 12 and np.ptp(y[m]) < 0.01 * abs(y[m].mean()))


def classify(t, y, f, cut, mode):
    if f is None:
        return None, "sin ajuste interior"
    if f["amplitude"] <= 0:
        return None, "sentido inverso"
    estimate = clock(f["tau"], cut)
    if estimate < t[0] or estimate > t[-1]:
        return None, "fuera de ventana"
    if mode != "libre":
        if f["amplitude"] < 0.5 or f["r2"] < 0.5:
            return None, "débil o ajuste pobre"
        threshold = f["top"] - f["amplitude"] * (1 - cut / 100)
        run = np.convolve(
            (y >= threshold).astype(int), np.ones(6, dtype=int), mode="valid"
        )
        if not np.any(run == 6):
            return None, "cruce sin confirmar"
    if mode == "meseta" and not plateau(t, y):
        return None, "cola variable"
    return estimate, "admitida"


def statuses(xs):
    vals = [x for x in xs if x is not None]
    return {
        "n": len(vals),
        "eligible": len(xs),
        "mae": mean(map(abs, vals)) if vals else None,
        "bias": mean(vals) if vals else None,
        "hits": sum(abs(x) < 0.5 - 1e-9 for x in vals),
    }


def metrics(rows, channel, cut, mode):
    reasons = Counter()
    controls = Counter(detenida=0, nula=0)
    observed = []
    vs90 = []
    right = spurious = 0
    slow = []
    for r in rows:
        f = r[channel]
        a, why = classify(r["seconds"], f["y"], f["fit"], cut, mode)
        reasons[why] += 1
        q = r["truth"][str(cut)]
        # Diferencia desde el comienzo programado de retirada, incluyendo el sesgo de inicio.
        if q is not None:
            observed.append(None if a is None else a - q)
        elif r["case"] == "llega":
            right += 1
            spurious += int(a is not None)
        if r["case"] == "llega":
            v = None if a is None else a - r["T"]
            vs90.append(v)
            if 6 <= r["T"] < 8:
                slow.append(v)
        elif a is not None:
            controls[r["case"]] += 1
    return {
        "files": len(rows),
        "reasons": dict(reasons),
        "versusSameCut": statuses(observed),
        "versusT90": statuses(vs90),
        "slowT90": statuses(slow),
        "crossingUnobserved": right,
        "emittedWhenUnobserved": spurious,
        "emittedOnT90Controls": dict(controls),
    }


def synthetic():
    # Una sola traza visible y dos amplitudes de referencia distintas.
    # Ajustar un techo libre no verifica el retorno al color de referencia.
    t = np.arange(14, 301) / 30
    return [
        {
            "scale": s,
            "true90": at_level((1 - 10 ** (-np.arange(301) / 30 / 6)) * s, 90),
            "knownRest": 120 + 7.12 / s,
            "fit": fit(t, 120 + 7.12 * (1 - 10 ** (-t / 6))),
        }
        for s in (1, 0.89)
    ]


def main():
    data = json.loads((WORK / "colores456.json").read_text())
    rows = []
    for r, d in zip(development(), data, strict=True):
        if d["sha"] != r["sha"] or d["key"] != r["key"]:
            raise ValueError("Desalineación de perfiles")
        t = np.array(d["seconds"])
        red, green, _ = np.array(d["RGB"]).T
        rec = {
            "key": r["key"],
            "crf": r["crf"],
            "family": r["family"],
            "seconds": t,
            "case": r["case"],
            "truth": r["crossings"],
            "T": r["T"],
            "onsetError": d["start"] - r["start"],
        }
        for label, y in [
            ("red", red),
            ("minusRed", -red),
            ("difference", red - green),
            ("minusGreen", -green),
        ]:
            rec[label] = {"y": y, "fit": fit(t, y)}
        # Sensibilidad retrospectiva. Retener el signo elegido por el ajuste.
        f = rec["red"]["fit"]
        rec["freeRed"] = rec["minusRed"] if f and f["amplitude"] < 0 else rec["red"]
        rec["change"] = (
            np.mean(d["RGB"][-15:], axis=0) - np.mean(d["RGB"][:15], axis=0)
        ).tolist()
        rows.append(rec)
    if len({r["key"] for r in rows}) != 144:
        raise ValueError("Se requieren 144 archivos")
    report = {
        "clips": len(rows),
        "hands": 16,
        "frameSizes": sorted({tuple(d["shape"]) for d in data}),
        "onsetMedian": median(abs(r["onsetError"]) for r in rows),
        "onsetMax": max(abs(r["onsetError"]) for r in rows),
        "ideal": synthetic(),
        "groups": {},
    }
    for name, subset in [
        ("todos", rows),
        *((f"crf{c}", [r for r in rows if r["crf"] == c]) for c in [0, 18, 28]),
        *((f, [r for r in rows if r["family"] == f]) for f in ["hill", "doble"]),
    ]:
        subset = (
            [r for r in subset if r["case"] != "nula"]
            if name in ("hill", "doble")
            else subset
        )
        report["groups"][name] = {
            channel: {
                mode: {
                    str(cut): metrics(subset, channel, cut, mode)
                    for cut in [90.0, 95.0]
                }
                for mode in (
                    ["libre", "confirmado", "meseta"]
                    if channel in ("red", "freeRed")
                    else ["confirmado"]
                )
            }
            for channel in ["freeRed", "red", "minusRed", "difference", "minusGreen"]
        }
    report["direction"] = {}
    for case in ("llega", "detenida", "nula"):
        delta = np.asarray([r["change"] for r in rows if r["case"] == case])
        report["direction"][case] = {
            "n": len(delta),
            "medianRGB": np.median(delta, axis=0).tolist(),
            "decliningRGB": (delta < 0).sum(axis=0).tolist(),
        }
    report["idealCurves"] = {}
    for family in ["hill", "doble"]:
        curves = [
            r
            for r in development()
            if r["case"] == "llega" and r["family"] == family and r["crf"] == 0
        ]
        t = np.arange(14, 301) / 30
        report["idealCurves"][family] = {}
        for p in CUTS:
            bias = []
            for r in curves:
                f = fit(t, np.asarray(r["recovery"])[14:])
                if r["crossings"][str(p)] is not None:
                    bias.append(
                        None
                        if f is None
                        else clock(f["tau"], p) - r["crossings"][str(p)]
                    )
            report["idealCurves"][family][str(p)] = dict(
                curves=len(curves), **statuses(bias)
            )
    (HERE / "Resultados456.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    records = [
        {
            k: v
            for k, v in r.items()
            if k in ("key", "crf", "family", "case", "T", "onsetError")
        }
        | {
            "fitRed": r["red"]["fit"],
            "plateau": plateau(r["seconds"], r["red"]["y"]),
            "change": r["change"],
            "timesFreeRed": {
                str(p): classify(
                    r["seconds"], r["freeRed"]["y"], r["freeRed"]["fit"], p, "libre"
                )
                for p in CUTS
            },
            "timesRed": {
                str(p): classify(
                    r["seconds"], r["red"]["y"], r["red"]["fit"], p, "confirmado"
                )
                for p in CUTS
            },
        }
        for r in rows
    ]
    (HERE / "Ajustes456.json").write_text(
        json.dumps(records, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
