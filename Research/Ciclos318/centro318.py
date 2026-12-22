"""Selector geométrico de una película.

Compara el centro previo y la huella corregida en la retícula de 144 × 256.
Las dos escenas de cada mano comparten el pliegue de su campaña. Durante el
entrenamiento se recalcula la huella omitiendo esa campaña. El objetivo de la
regresión regularizada son las dos distancias al centro programado en reposo.
La campaña 143 queda fuera de los ajustes de huella y de selección. Sus T90
se usan para comparar relojes internos 316, que ya usaron esa campaña para
elegir sus pasos de entrenamiento. Este análisis es de desarrollo.

Con el repositorio y los videos, --extraer reconstruye la tabla y el informe.
Con NumPy y la tabla, sin opciones, se reproduce el informe. --comprobar
contrasta los centros reconstruidos y los del lector anterior en dos MP4.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build"
CACHE = BUILD / "ciclos318/centro"
TABLE = ROOT / "Centro318.csv"
REPORT = ROOT / "Centro318.json"
TRAIN = (125, 131, 137)
TEST = 143
FIELDS = (
    "displacement",
    "radius",
    "drift",
    "spread",
    "support",
    "previousX",
    "previousY",
    "printX",
    "printY",
)


def ridge(x, y, alpha):
    mu = x.mean(0)
    sd = x.std(0).clip(0.01)
    z = (x - mu) / sd
    bias = y.mean(0)
    w = np.linalg.solve(z.T @ z + alpha * np.eye(x.shape[1]), z.T @ (y - bias))
    return {
        "mu": mu.tolist(),
        "sd": sd.tolist(),
        "intercept": bias.tolist(),
        "weights": w.tolist(),
    }


def apply(p, x):
    return (x - p["mu"]) / p["sd"] @ np.asarray(p["weights"]) + p["intercept"]


@lru_cache(None)
def footprint(campaign):
    """La geometría de entrenamiento se predice con la huella de otras campañas."""
    params = json.loads((ROOT.parent / "Ciclos312/Huella317.json").read_text())
    if campaign == TEST:
        return params["model"], params["features"]
    assert campaign in TRAIN
    with (ROOT.parent / "Ciclos312/Huella317.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if int(r["cohort"]) in TRAIN and int(r["cohort"]) != campaign and r["x"]
        ]
    keys = params["features"]
    x = np.array([[float(r[k]) for k in keys] for r in rows])
    y = np.array(
        [
            [
                (float(r["goalX"]) - float(r["x"]))
                * float(r["side"])
                / float(r["radius"]),
                (float(r["goalY"]) - float(r["y"])) / float(r["radius"]),
            ]
            for r in rows
        ]
    )
    return ridge(x, y, params["choice"] * len(rows) / params["train"]), keys


def centers(path, model, keys, profiles=False):
    from dataclasses import replace

    import cv2 as cv
    from atlas80 import locations, windows
    from atlas181 import M
    from huella317 import descriptor
    from local142 import decode, engine, points, run, segment
    from registro313 import rays, transport
    from reposo69 import GRID
    from tejido312 import associate, previous, reference_points
    from textura71 import SCALE, relief

    t, x = decode(path)
    seg = segment(t, x)
    if isinstance(seg, str):
        return "retiro", None, None
    press = x[(t >= seg["start"] - 0.65) & (t <= seg["start"] - 0.33)]
    if not len(press):
        return "contacto", None, None
    hold = cv.resize(
        np.median(press, axis=0).astype("f"), (144, 256), interpolation=cv.INTER_LINEAR
    )
    frames = windows(path, seg)
    a = descriptor(frames[0], hold)
    if a is None:
        return "huella", None, None
    p, r, side, f = a
    data = {f"f{i}": v for i, v in enumerate(f)}
    delta = apply(model, np.asarray([data[k] for k in keys])) * [side, 1] * r
    corrected = p + delta
    if not (2 <= corrected[0] < 142 and 2 <= corrected[1] < 254):
        return "borde", None, None
    z, q = run(engine().tracker, x[seg["ids"]][None])
    h = points(t, x, seg, z[0], q[0])
    if isinstance(h, str):
        return "previo", None, None
    old = M[:, 0] @ locations(h)[0, :127]
    m = int(np.searchsorted(GRID, h["delta"] + 0.5))
    origins = (z[0, :, m : m + 2, 0, 5:7] + 0.5) * SCALE - 0.5
    spread = np.linalg.norm(origins - old, axis=-1).mean()
    pre = previous(frames[0], hold)
    post = associate(pre, frames[1])
    if post is None:
        return "asociación", None, None
    flow = transport(
        relief(frames[0]),
        relief(frames[1]),
        reference_points(pre),
        reference_points(post),
    )
    if flow is None:
        return "registro", None, None
    shift = p @ flow[0] + flow[1] - p
    err = corrected - old
    distance = np.linalg.norm(err)
    axis = err / max(distance, 0.5)
    disp = post.center - pre.center
    # Si el centro antiguo sigue el movimiento antes de quedar visible, la huella
    # puede recuperar parte de ese desplazamiento inicial.
    features = {
        "previousX": old[0],
        "previousY": old[1],
        "printX": corrected[0],
        "printY": corrected[1],
        "radius": r,
        "support": h["support"],
        "spread": spread,
        "displacement": distance,
        "drift": np.linalg.norm(shift),
        "projection": -axis @ shift,
        "change": np.linalg.norm(delta),
        "alignment": axis @ delta,
        "motionResidual": np.linalg.norm(err + shift),
        "shapeDrift": np.linalg.norm(disp - shift),
        "eccentricity": np.linalg.norm(old - p) / r,
        "axial": (err @ pre.direction),
        "lateral": err[0] * side,
        "shape": post.radius - r,
        "originSpread": np.std(origins[:, 0, :], axis=0).sum(),
        "relative": distance / r,
        "driftRelative": np.linalg.norm(shift) / r,
        "oldMotion": np.linalg.norm(h["xy"][14, 0] - h["origin"]),
        "strength": flow[2],
        "width": f[4],
        "contact": f[6],
        "direction": f[0],
        "quality": float(h["vis"][:3].mean()),
    }
    if not np.isfinite(list(features.values())).all():
        return "datos", None, None
    alternate = None
    if profiles:
        end = associate(post, frames[-1])
        if end is not None:
            result = rays(frames, replace(pre, center=corrected), post, end)
            if result is not None:
                alternate = result[0][0]
    return "ok", {k: float(value) for k, value in features.items()}, alternate


def jobs():
    hands = set()
    for g in (*TRAIN, TEST):
        folder = BUILD / f"ciclos{g - 5}/estres"
        rows = json.loads((folder / "reto.json").read_text())
        assert len(rows) == 768
        for i in range(0, len(rows), 8):
            a, b = rows[i], rows[i + 4]
            assert (a["arm90"], b["arm90"]) == ("limpio", "movimiento")
            assert a["seed"] == b["seed"] and a["seed"] not in hands
            hands.add(a["seed"])
            for row in (a, b):
                yield g, folder, row
    assert len(hands) == 384


def training_example(job):
    from textura71 import SCALE

    g, folder, row = job
    record = {"cohort": g, "seed": row["seed"], "key": row["key"], "arm": row["arm90"]}
    path = folder / "reto/clips" / (row["key"] + ".mp4")
    status, data, view = centers(path, *footprint(g), profiles=g == TEST)
    record["status"] = status
    if data is not None:
        goal = (np.asarray(row["xy"][0]) + 0.5) * SCALE - 0.5
        record.update(data)
        for k in ("previous", "print"):
            record[k + "Offset"] = float(
                np.linalg.norm([data[k + "X"], data[k + "Y"]] - goal)
            )
        if view is not None:
            from atlas181 import detail
            from datos186 import transform
            from local142 import registered

            raw, _ = registered(path)
            assert raw is not None
            pair = transform(detail(np.stack([raw, view])))
            np.save(CACHE / (row["key"] + ".npy"), pair)
            record["T"] = row["T"]
    return record


def extract():
    from extraer314 import init

    CACHE.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(3, initializer=init) as pool:
        records = []
        for r in pool.map(training_example, jobs()):
            records.append(r)
            if len(records) % 32 == 0:
                print(
                    len(records),
                    sum(row["status"] == "ok" for row in records),
                    flush=True,
                )
    (CACHE / "data.json").write_text(json.dumps(records, allow_nan=False))


FEATURES = (
    "radius",
    "displacement",
    "spread",
    "support",
    "drift",
    "projection",
    "change",
    "alignment",
    "motionResidual",
    "shapeDrift",
    "eccentricity",
    "axial",
    "lateral",
    "shape",
    "originSpread",
    "relative",
    "driftRelative",
    "oldMotion",
    "strength",
    "width",
    "contact",
    "direction",
    "quality",
)


def matrix(rows):
    return np.array([[float(r[k]) for k in FEATURES] for r in rows])


def estimate(model, x):
    # La diferencia de los errores de distancia no puede superar la separación.
    scale = x[..., FEATURES.index("displacement")]
    bounded = np.clip(apply(model, x), 0, None)
    gain = np.clip(bounded[..., 0] - bounded[..., 1], -scale, scale)
    return gain, bounded


def train(rows):
    # Ajustar solo con errores geométricos. Las dos variantes de cada mano
    # pertenecen siempre a la misma campaña.
    assert all(int(r["cohort"]) in TRAIN for r in rows)
    x = matrix(rows)
    y = np.array([[float(r["previousOffset"]), float(r["printOffset"])] for r in rows])
    cohorts = np.array([int(r["cohort"]) for r in rows])
    scores = {}
    for penalty in (3, 30, 300, 3000):
        predicted = np.empty(len(x))
        for group in TRAIN:
            use = cohorts != group
            model = ridge(x[use], y[use], penalty * use.mean())
            predicted[~use] = estimate(model, x[~use])[0]
        scores[str(penalty)] = float(np.mean((predicted - y[:, 0] + y[:, 1]) ** 2))
    choice = int(min(scores, key=scores.get))
    return {
        "keys": list(FEATURES),
        "ridge": ridge(x, y, choice),
        "alpha": choice,
        "cross_validation_mse": scores,
        "samples": len(rows),
        "hands": len({r["seed"] for r in rows}),
    }


def output(status, data=None, model=None):
    if status != "ok":
        return {
            "status": status,
            "advantage": 0.0,
            "expectedOld": 0.0,
            "expectedPrint": 0.0,
            **dict.fromkeys(FIELDS, 0.0),
        }
    gain, estimates = estimate(model, matrix([data])[0])
    return {
        "status": "ok",
        "advantage": float(gain),
        "expectedOld": float(estimates[0]),
        "expectedPrint": float(estimates[1]),
        **{k: data[k] for k in FIELDS},
    }


@lru_cache(maxsize=1)
def parameters():
    report = json.loads(REPORT.read_text())
    assert report["selector"]["keys"] == list(FEATURES)
    return (
        report["selector"]["ridge"],
        report["footprint"]["model"],
        report["footprint"]["features"],
    )


def observe(path):
    """Solo MP4. advantage > 0 predice menor error de centro con la huella.

    Las distancias usan píxeles sobre 144 × 256. Un rechazo se indica siempre
    con status != "ok". En ese caso los ceros no representan mediciones.
    """
    if not Path(path).is_file():
        return output("video")
    model, correction, keys = parameters()
    try:
        status, data, _ = centers(Path(path), correction, keys)
    except (ValueError, OSError):
        return output("video")
    return output(status, data, model)


def check():
    """Cotejar una toma de cada brazo con el registro histórico y el CSV."""
    from extraer314 import init
    from local142 import registered
    from trayectoria306 import trace

    init()
    with TABLE.open() as f:
        test = [r for r in csv.DictReader(f) if int(r["cohort"]) == TEST]
    videos = BUILD / f"ciclos{TEST - 5}/estres/reto/clips"
    failed = observe(videos / "no-existe.mp4")
    assert failed["status"] != "ok" and all(
        v == 0.0 for k, v in failed.items() if k != "status"
    )
    for arm in ("limpio", "movimiento"):
        r = next(r for r in test if r["arm"] == arm and r["T"])
        src = videos / (r["key"] + ".mp4")
        found = observe(src)
        assert found["status"] == "ok"
        assert all(np.isfinite(v) for k, v in found.items() if k != "status")
        assert abs(found["advantage"]) <= found["displacement"]
        with trace() as log:
            raw, _ = registered(src)
        assert raw is not None
        np.testing.assert_allclose(
            log["zones"][0, 0, :2], [found["previousX"], found["previousY"]], atol=2e-5
        )
        np.testing.assert_allclose(
            [found[k] for k in FIELDS], [float(r[k]) for k in FIELDS], atol=2e-5
        )
        print(arm, "coincide con registro y tabla")


def export():
    from extraer314 import init
    from senal315 import predict

    init()
    rows = json.loads((CACHE / "data.json").read_text())
    valid = [r for r in rows if r.get("T") is not None]
    assert valid and all(r["cohort"] == TEST for r in valid)
    profiles = np.concatenate(
        [np.load(CACHE / (r["key"] + ".npy"), allow_pickle=False) for r in valid]
    )
    times = np.median(predict(profiles)[:, :, 1], axis=1).reshape(len(valid), 2)
    for r, (old, corrected) in zip(valid, times, strict=True):
        r.update(previousTime=old, printTime=corrected)
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(
            f, sorted(set().union(*(r.keys() for r in rows))), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def metrics(values):
    return {
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "p90": float(np.quantile(values, 0.9)),
    }


def paired(rows, difference):
    """El signo positivo representa una reducción del error frente al registro previo."""
    identifiers = np.array([r["seed"] for r in rows])
    hands, group = np.unique(identifiers, return_inverse=True)
    sums = np.bincount(group, weights=difference)
    counts = np.bincount(group)
    weights = np.random.default_rng(318143).dirichlet(np.ones(len(hands)), 10000)
    mean = (weights @ sums) / (weights @ counts)
    return {
        "hands": len(hands),
        "mean": float(difference.mean()),
        "better": int((difference > 0).sum()),
        "worse": int((difference < 0).sum()),
        "interval95": np.quantile(mean, [0.025, 0.975]).tolist(),
    }


def subgroup(rows, model):
    ok = [r for r in rows if r["status"] == "ok"]
    timed = np.array([bool(r["T"]) for r in ok])
    adv, _ = estimate(model, matrix(ok))
    # Regla fija de selección en esta prueba. El modelo de fecha no se usa
    # para aprender el selector ni para determinar su margen.
    use = adv > 0.5
    out = {
        "n": len(rows),
        "available": len(ok),
        "hands": len({r["seed"] for r in ok}),
        "chosePrint": int(use.sum()),
        "timed": int(timed.sum()),
        "changedTime": int(use[timed].sum()),
    }
    offsets = {}
    dates = {}
    for label, select in zip(
        ("previous", "print", "selector"),
        (np.zeros(len(ok), bool), np.ones(len(ok), bool), use),
        strict=True,
    ):
        offset = np.array(
            [
                float(r[("print" if v else "previous") + "Offset"])
                for r, v in zip(ok, select, strict=True)
            ]
        )
        error = np.array(
            [
                abs(float(r[("print" if v else "previous") + "Time"]) - float(r["T"]))
                for r, v in zip(ok, select, strict=True)
                if r["T"]
            ]
        )
        offsets[label] = offset
        dates[label] = error
        out[label] = {
            "pixelError": metrics(offset),
            "within3": int((offset < 3).sum()),
            "secondsError": metrics(error),
            "hit": int((error < 0.5).sum()),
            "large": int((error >= 1).sum()),
        }
    out["pixelGain"] = paired(ok, offsets["previous"] - offsets["selector"])
    out["timeGain"] = paired(
        [r for r in ok if r["T"]], dates["previous"] - dates["selector"]
    )
    out["predictionMAE"] = float(
        np.abs(offsets["previous"] - offsets["print"] - adv).mean()
    )
    out["possibleGainPx"] = float(
        np.maximum(offsets["previous"] - offsets["print"], 0).mean()
    )
    return out


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows}) == 768
    assert len({r["seed"] for r in rows}) == 384
    for group in (*TRAIN, TEST):
        by = [r for r in rows if int(r["cohort"]) == group]
        assert len(by) == 192 and len({r["seed"] for r in by}) == 96
        for arm in ("limpio", "movimiento"):
            assert len({r["seed"] for r in by if r["arm"] == arm}) == 96
    teach = [r for r in rows if int(r["cohort"]) in TRAIN and r["status"] == "ok"]
    assert all(not r["T"] for r in teach)
    test = [r for r in rows if int(r["cohort"]) == TEST]
    assert not {r["seed"] for r in test} & {r["seed"] for r in teach}
    selector = train(teach)
    geometry = (
        json.loads((ROOT.parent / "Ciclos312/Huella317.json").read_text())
        if (ROOT.parent / "Ciclos312/Huella317.json").is_file()
        else json.loads(REPORT.read_text())["footprint"]
    )
    result = {
        "selector": selector,
        "footprint": {k: geometry[k] for k in ["model", "features"]},
        "train": list(TRAIN),
        "test": TEST,
        "marginPixels": 0.5,
    }
    for category in ("both", "limpio", "movimiento"):
        sample = [r for r in test if category == "both" or r["arm"] == category]
        result[category] = subgroup(sample, selector["ridge"])
        print(category, result[category])
    REPORT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    parameters.cache_clear()


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    if "--comprobar" in sys.argv:
        check()
        sys.exit()
    if "--extraer" in sys.argv:
        extract()
    if "--extraer" in sys.argv or "--exportar" in sys.argv:
        export()
    audit()
