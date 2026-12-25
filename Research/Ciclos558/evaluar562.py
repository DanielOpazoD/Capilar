"""Reproducir las tablas con los resultados anónimos de simulación. No carga videos ni ejecuta entrenamiento."""

import csv
import json

import numpy as np

from paneles558 import HERE, NEW


def take(d, i):
    return {k: v[i] for k, v in d.items()}


def scalar(x):
    return float(x) if np.isfinite(x) else None


def mean(x):
    return float(np.mean(x)) if len(x) else None


def score(d, key):
    v = d["visible"]
    y = d["y"]
    c = d["control"]
    a = d["anatomy"]
    p = d[key]
    sent = np.isfinite(p)
    ok = sent & v & a & (abs(p - y) < 0.5)
    slow = v & (y >= 6)
    at = sent & v
    fp = c & sent
    return dict(
        cifras=int(sent.sum()),
        visibles=int(v.sum()),
        cifrasVisibles=int(at.sum()),
        aciertos=int(ok.sum()),
        cobertura=mean(ok[v]),
        manos=len(set(d["seed"][ok])),
        error=mean(abs(p[at] - y[at])),
        maxError=scalar(max(abs(p[at] - y[at]), default=np.nan)),
        lentos=int(slow.sum()),
        cifrasLentas=int((at & slow).sum()),
        aciertosLentos=int(ok[slow].sum()),
        manosLentas=len(set(d["seed"][ok & slow])),
        errorLento=mean(abs(p[at & slow] - y[at & slow])),
        controles=int(c.sum()),
        fp=int(fp.sum()),
        manosFP=len(set(d["seed"][fp])),
        nulos=int((fp & (d["case"] == "nula")).sum()),
        detenidos=int((fp & (d["case"] == "detenida")).sum()),
        pendientes=int((~v & ~c).sum()),
        anticipadas=int((sent & ~v & ~c).sum()),
        tejidoIncorrecto=int((sent & ~a).sum()),
        errorGrande=int((at & (abs(p - y) >= 0.5)).sum()),
    )


def summary(d):
    base = score(d, "original")
    proposal = score(d, "pred")
    old = np.isfinite(d["original"])
    new = np.isfinite(d["pred"])
    sent = new & ~old
    incorrect = ~d["visible"] | ~d["anatomy"]
    rescue = sent & ~incorrect
    poor = abs(d["pred"] - d["y"]) >= 0.50
    props = dict(
        nuevosFP=int((sent & d["control"]).sum()),
        nuevasAnticipaciones=int((sent & ~d["control"] & ~d["visible"]).sum()),
        nuevosTejidos=int((sent & ~d["anatomy"]).sum()),
        nuevosErrores=int((rescue & poor).sum()),
        nuevosAciertos=int((rescue & ~poor).sum()),
        perdidas=int(
            (old & ~new & ~incorrect & (abs(d["original"] - d["y"]) < 0.5)).sum()
        ),
    )
    props["segura"] = not any(
        props[k]
        for k in ("nuevosFP", "nuevasAnticipaciones", "nuevosTejidos", "nuevosErrores")
    )
    v = d["visible"]
    sv = v & (d["y"] >= 6)
    g = d["eligible"]
    return dict(
        archivos=len(v),
        manos=len(set(d["seed"])),
        base=base,
        candidato=proposal,
        cambio=props,
        filtros=dict(
            identidad=int((sv & d["tracked"]).sum()),
            preliminares=int((sv & g).sum()),
            preliminaresBien=int(
                (sv & g & d["anatomy"] & (abs(d["estimate"] - d["y"]) < 0.5)).sum()
            ),
            controlesPreliminares=int((g & d["control"]).sum()),
        ),
    )


def forced(d):
    assert np.all(d["visible"])
    n = len(d["y"])
    out = {}
    for key in [
        "elapsed",
        "raw556",
        "arm0",
        "arm1",
        "arm2",
        "arm3",
        "clock",
        "time0",
        "time1",
        "time2",
        "time3",
        "forecast",
        "estimate",
    ]:
        u = d[key] - d["y"]
        assert np.isfinite(u).all()
        out[key] = dict(
            mae=mean(abs(u)),
            sesgo=mean(u),
            mediana=scalar(np.median(abs(u))) if n else None,
            cerca=int((abs(u) < 0.5).sum()),
            utiles=int(((abs(u) < 0.5) & d["anatomy"]).sum()),
            p90=float(np.quantile(abs(u), 0.90)) if n else None,
        )
    return dict(n=n, manos=len(set(d["seed"])), relojes=out)


def boot(d, slow):
    # Remuestreo pareado por mano, con los códecs del mismo caso dentro de su clúster.
    use = d["visible"] & ((d["y"] >= 6) if slow else True)
    _, index = np.unique(d["seed"][use], return_inverse=True)
    if not use.any():
        return {}
    y = d["y"][use]
    err = abs(d["estimate"][use] - y) - abs(d["raw556"][use] - y)

    def correct(k):
        return (abs(d[k][use] - y) < 0.50) & d["anatomy"][use]

    delta = correct("pred").astype(float) - correct("original")
    n = np.bincount(index)
    w = np.random.default_rng(562).integers(len(n), size=(5000, len(n)))

    def interval(x):
        stat = np.bincount(index, weights=x)[w].sum(1) / n[w].sum(1)
        return [float(i) for i in np.quantile(stat, [0.025, 0.975])]

    return dict(manos=len(n), cambioMAE=interval(err), cambioCobertura=interval(delta))


def pair(d):
    # Comparación emparejada con la detención de la misma mano y el mismo códec.
    i = np.flatnonzero(d["visible"] & (d["y"] >= 6))
    assert (
        (d["case"][i + 3] == "detenida").all()
        and (d["seed"][i] == d["seed"][i + 3]).all()
        and (d["crf"][i] == d["crf"][i + 3]).all()
    )

    def compare(key):
        x = d[key][i] - d[key][i + 3]
        return [int((x > 0).sum()), int((x == 0).sum()), int((x < 0).sum())]

    return {k: compare(k) for k in ("hit556", "hit", "confirmation", "cross", "score")}


def csv_rows(d):
    cols = [
        "group",
        "cut",
        "id",
        "seed",
        "case",
        "crf",
        "glove",
        "neighbor",
        "light",
        "motion",
        "gain",
        "Tlimit",
        "actual",
        "visible",
        "anatomy",
        "y",
        "original",
        "pred",
        "reason",
        "eligible",
        "score",
        "tracked",
        "both",
        "raw556",
        "clock",
        "forecast",
        "estimate",
        "elapsed",
        "cross",
        "post",
        "stall",
        "confirmation",
        "time0",
        "time1",
        "time2",
        "time3",
    ]
    with (HERE / "Tomas562.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for a in zip(*(d[k] for k in cols), strict=True):
            w.writerow(
                [
                    v
                    if not isinstance(v, np.floating)
                    else (round(float(v), 6) if np.isfinite(v) else "")
                    for v in a
                ]
            )


def run():
    with np.load(HERE / "Examen562.npz", allow_pickle=False) as f:
        d = dict(f)
    assert len(d["y"]) == 3 * 9 * sum(n for _, n in NEW.values())
    csv_rows(d)
    results = {}
    for cut in [6, 7, 8]:
        panel = take(d, d["cut"] == cut)
        assert (
            len(set(panel["id"])) == len(panel["id"])
            and ((panel["y"] == 0) == panel["control"]).all()
        )
        assert np.max(panel["end"]) <= 8
        groups = {k: summary(take(panel, panel["group"] == k)) for k in NEW}
        allrows = summary(panel)
        visible = panel["visible"]
        slow = visible & (panel["y"] >= 6)
        groups["total"] = allrows
        results[str(cut)] = dict(
            grupos=groups,
            forzadas=forced(take(panel, visible)),
            lentas=forced(take(panel, slow)),
            IC=boot(panel, False),
            ICLentas=boot(panel, True),
            pares=pair(panel),
        )
    main = results["8"]
    g = main["grupos"]
    main["promover"] = bool(
        all(
            g[k]["candidato"]["aciertosLentos"] > g[k]["base"]["aciertosLentos"]
            for k in ("ensayo", "replica")
        )
        and all(
            g[k]["cambio"]["segura"]
            and (
                g[k]["candidato"]["error"] is None or g[k]["candidato"]["error"] < 0.50
            )
            for k in NEW
        )
    )
    # En caso de un fallo adicional en un corte secundario tampoco se recomienda su despliegue.
    main["seguridadOtrosCortes"] = all(
        results[k]["grupos"]["total"]["cambio"]["segura"] for k in ("6", "7")
    )
    extra = {}
    for k in ["crf", "light", "motion", "glove", "neighbor"]:
        detail = {}
        for value in sorted(set(panel[k])):
            sl = panel[k] == value
            detail[str(value)] = dict(
                politica=summary(take(panel, sl)),
                forzadas=forced(take(panel, sl & slow)),
            )
        extra[k] = detail
    main["detalle"] = extra
    main["dosSegundosExtra"] = {
        k: score(take(panel, panel["group"] == k), "post") for k in NEW
    }
    main["dosSegundosExtra"]["total"] = score(panel, "post")
    assert np.all((np.isnan(panel["post"])) | (panel["post"] == panel["estimate"]))
    main["lentas"]["constante7Informada"] = mean(abs(panel["y"][slow] - 7.0))
    main["lentas"]["constante7Cerca"] = int((abs(panel["y"][slow] - 7.0) < 0.5).sum())
    # Descripción por subintervalo del sesgo de selección, sin usar la duración como entrada.
    main["bandas"] = {
        str(lo): forced(take(panel, visible & (panel["y"] >= lo) & (panel["y"] < hi)))
        for lo, hi in [(0, 3), (3, 5), (5, 6), (6, 7), (7, 7.5), (7.5, 8.001)]
    }
    (HERE / "Resultados562.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    for k, r in g.items():
        m = r["candidato"]
        print(
            k,
            m["aciertos"],
            "/",
            m["visibles"],
            "lentos",
            m["aciertosLentos"],
            "/",
            m["lentos"],
            "FP",
            m["fp"],
            "errores",
            m["errorGrande"],
            "adelantos",
            m["anticipadas"],
        )
    print("Promover", main["promover"])
    return results


if __name__ == "__main__":
    run()
