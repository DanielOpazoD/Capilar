"""Ablación posterior al examen. Solo cambia el muestreo óptico, conservando pesos y reglas."""

from collections import Counter
from unittest.mock import patch

import numpy as np
from evaluar61 import score

import banco67
from banco67 import HERE, ROOT, save
from estabilidad67 import OFFSETS, arguments, protect
from evaluar67 import metrics
from evidencias67 import features
from relevo67 import POLICY, apply, manifest, proposals, read, reader, source
from replica67 import IDS
from trayectoria67 import clock


def checks(o, p, rule):
    if o is None:
        return {"observacion": False}
    c = o["rest"]
    f = o["diagnostic"]
    flags = {
        "reposo": c is not None,
        "contraste": c is not None and c["amp0"] >= 5.0,
        "vuelta": c is not None and -0.07 < c["end0"] < 0.10 and -0.07 < c["end1"] < 0.10,
        "cambio": c is not None
        and c["change1"] > 0.045
        and c["middle1"] > 0.25
        and c["before1"] - c["end1"] > 0.020,
        "rango": 5.70 <= p["t"] <= 8.85,
        "dispersion": f["spread"] < 1.0,
        "visible": f["latevis"] > 0.88 and f["vmin"] > 0.65,
        "salto": f["jitter"] < 2.5,
        "progresion": f["peak"] > 0.022,
        "probMin": f["minprob"] > 0.30,
        "deficit": f["remain"] < 0.14,
    }
    assert all(flags.values()) == p["ready"]
    flags["umbral"] = p["scores"][rule["method"]] > rule["above"]
    assert all(flags.values()) == bool(apply(None, p, rule))
    return flags


def exact(name, rows):
    # Intervención solo para el diagnóstico posterior. Reemplazar coordenadas del muestreo
    # por las del generador. La estima neuronal de reposo y las predicciones no se alteran.
    items = []
    for i, r in enumerate(rows):
        if i % 6 == 0:
            seed = r["seed"]
            with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as f:
                x, gt = f["rgb"], f["z"][..., :2]
            with np.load(ROOT / "pred" / f"{seed}.npz", allow_pickle=False) as f:
                z, q = f["z"], f["q"]
        j = i % 6
        assert seed == r["seed"]
        obs = features(x[j], z[j], q[j], clock(len(x[j]), r["fps"]), aligned=gt[j])
        items.append(dict(key=r["key"], observation=obs))
    return items


def audit(name, mode, data, rule):
    rows = read(ROOT / f"{name}-conservadas.json")
    base = read(ROOT / f"{name}-base.json")
    oracle = mode == "simulador"
    items = exact(name, rows) if oracle else source(name, mode)
    outputs = proposals(items, data)
    results = []
    for i, (r, b, item, p) in enumerate(zip(rows, base, items, outputs, strict=True)):
        assert r["key"] == b["key"] == item["key"]
        event = b["event"]
        passed = apply(None, p, rule)
        checks_ = {}
        if event is None:
            checks_ = checks(item["observation"], p, rule)
            if passed:
                args, xy = arguments(name, r, i % 6)
                if oracle:
                    with np.load(ROOT / name / f"{r['seed']}.npz", allow_pickle=False) as f:
                        xy = f["z"][i % 6, ..., :2]
                more = proposals(
                    [
                        dict(
                            observation=features(
                                *args, mode="anclado" if oracle else mode, aligned=xy, shift=d
                            )
                        )
                        for d in OFFSETS
                    ],
                    data,
                )
                event = protect(p, more, rule)
        y = score(r, event)
        if mode == "anclado":
            assert y == r["zonas"]
        results.append(
            dict(
                key=r["key"],
                T=r["T"],
                case=r["case"],
                condition=r["condition"],
                base=r["base"],
                trial=y,
                new=event is not None and b["event"] is None,
                central=bool(passed),
                checks=checks_,
            )
        )
    return results


def summarize(rows):
    slow = [r for r in rows if r["case"] == "lento"]
    details = {}
    for condition in ["estable", "usual", "giro"]:
        rr = [r for r in slow if r["condition"] == condition and r["base"]["seconds"] is None]
        c = Counter(k for r in rr for k, v in r["checks"].items() if not v)
        details[condition] = dict(
            previouslyUnmeasured=len(rr),
            failedChecks=dict(c),
            central=sum(r["central"] for r in rr),
            confirmed=sum(r["new"] for r in rr),
        )
    return dict(
        total=metrics(rows, "trial"),
        slow=metrics(slow, "trial"),
        added=metrics([r for r in rows if r["new"]], "trial"),
        keys=[r["key"] for r in rows if r["new"]],
        diagnostic=details,
    )


def main():
    cfg = read(POLICY)
    assert cfg["sources"] == manifest()
    data = reader()
    out = {}
    with patch.dict(banco67.SETS, replica=(IDS.start, len(IDS))):
        for mode in ("anclado", "fijo", "red", "simulador"):
            rows = []
            for name in ("examen", "camara", "replica"):
                rows.extend(audit(name, mode, data, cfg["rule"]))
            s = summarize(rows)
            out[mode] = s
            print(mode, s["added"], s["diagnostic"]["giro"], flush=True)
    save(HERE / "Contraste.json", out)


if __name__ == "__main__":
    main()
