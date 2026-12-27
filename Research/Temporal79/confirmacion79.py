"""Banco independiente de cien manos reservado para confirmación.

Reproducción desde Research/Temporal79 en una copia de trabajo limpia:
    . ./entorno.sh
    ../../build/r63/verificar/.venv/bin/python -Bu confirmacion79.py crear

La salida vive en build/r78 por compatibilidad con los lectores previos.
No se agregan métricas ni se alteran los umbrales. El lector usa 1120 filas.
"""

import os
import sys
from pathlib import Path

GROUP = "confirmacion79"
SEEDS = (3620001, 50)
ROOT = Path(__file__).resolve().parents[2] / "build" / "r78"
BANK = ROOT / GROUP


def setup():
    import banco78 as b

    b.BANKS[GROUP] = SEEDS
    b.GROUP = GROUP
    b.SEEDS = SEEDS
    os.environ["BANCO74"] = GROUP
    return b


def initial():
    b = setup()
    seeds = {SEEDS[0] + k + j * 1000 for k in range(50) for j in range(2)}
    assert len(seeds) == 100
    for g, (start, n) in b.BANKS.items():
        if g != GROUP:
            assert seeds.isdisjoint(
                {start + j * 1000 + k for j in range(2) for k in range(n)}
            )
    for base in ROOT.parent.glob("r[0-9]*"):
        for kind in ("entrena", "verifica", "examen", "replica"):
            for prefix in ("", "*/"):
                for f in base.glob(prefix + kind + "/*.json"):
                    assert not (f.stem.isdecimal() and int(f.stem) in seeds)
    BANK.mkdir(exist_ok=False)
    print("100 semillas independientes", flush=True)


def sensors():
    """Mismos extractores y validaciones de entrada78, usando el nombre nuevo."""
    import json
    from concurrent.futures import ProcessPoolExecutor

    import numpy as np

    import entrada78 as sensor

    source = ROOT / "referencia" / f"{GROUP}.json"
    manifest = sensor.read(source)
    data = source.with_suffix(".npy")
    assert sensor.digest(data) == manifest["digest"]
    previous = np.load(data, allow_pickle=False)
    rows = manifest["rows"]
    assert len(rows) == 1120 and all(r["group"] == GROUP for r in rows)
    assert len({r["key"] for r in rows}) == 1120
    records = {r["key"]: r for r in rows if r["q"]}
    arms = {r["seed"]: r["name"] for r in rows if r["name"] in ("examen", "replica")}
    assert len(arms) == 100
    jobs = []
    vals = {}
    audit = set()
    for key, r in records.items():
        if r["name"] != "temprana":
            continue
        mode = r["mode"]
        if "index" in r:
            vals[key] = previous[r["index"]]
            if mode in audit:
                continue
            audit.add(mode)
        jobs.append(
            (ROOT, GROUP, arms[r["seed"]], r["seed"], mode, key, r["q"]["start"])
        )
    with ProcessPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(sensor.early, j) for j in jobs]
        for seed, arm in arms.items():
            vals.update(sensor.original(BANK, arm, seed, records))
        for key, r in records.items():
            if r["name"] == "reto":
                vals[key] = np.load(BANK / "reto" / (key + ".npy"), allow_pickle=False)
        for future in futures:
            key, a = future.result()
            if key in vals:
                np.testing.assert_array_equal(vals[key], a)
            else:
                vals[key] = a
    assert records.keys() == vals.keys()
    x = np.stack([vals[k] for k in records])
    had74 = np.array(["index" in r for r in records.values()])
    assert (
        x.shape == (len(records), 38, 13, 24)
        and x.dtype == np.float16
        and np.isfinite(x).all()
    )
    np.testing.assert_array_equal(x[had74], previous)
    fields = {k: np.array([r["q"][k] for r in records.values()]) for k in sensor.FIELDS}
    assert all(np.isfinite(a).all() for a in fields.values())
    for k in ("key", "name", "seed"):
        fields[k] = np.array([r[k] for r in records.values()])
    sensor.DEST.mkdir(exist_ok=True)
    dest = sensor.DEST / f"{GROUP}.npz"
    partial = dest.with_suffix(".part.npz")
    np.savez(partial, x=x, had74=had74, **fields)
    partial.replace(dest)
    summary = {
        "group": GROUP,
        "total": 1120,
        "retained": len(records),
        "absent": 1120 - len(records),
        "before": len(previous),
        "additional": len(records) - len(previous),
        "reread": len(jobs),
        "duplicate_checks": len(audit),
        "source": sensor.digest(source),
        "sha256": sensor.digest(dest),
    }
    dest.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n")


def baseline():
    """Equivalente a referencia78.test_baseline con el nuevo nombre y tamaño."""
    import json

    b = setup()
    import archivo76
    import evaluar76
    import evaluar77
    import numpy as np

    import referencia78 as ref

    ref.torch.set_num_threads(2)
    evaluar77.verify()
    with b.registrar(GROUP):
        rows = evaluar76.evaluate(GROUP)
        x = archivo76.sensors(GROUP)
    assert len(rows) == 1120
    old = ref.aligned(rows)
    p = ref.inferir77.predict(ref.inferir77.load(ref.device()), x)
    for i in range(2):
        a = np.vstack(
            [
                ref.batch(
                    old[j : j + 256], x[j : j + 256], p[j : j + 256] if i else None
                )
                for j in range(0, len(x), 256)
            ]
        )
        np.save(ROOT / f"{GROUP}.{i}.npy", ref.outputs(old, a, bool(i)))
    (ROOT / f"{GROUP}.json").write_text(json.dumps(rows, allow_nan=False))


def orchestrate(create):
    import json
    import subprocess

    import entrada78

    def run(task, **kwargs):
        env = dict(os.environ, **{k: str(v) for k, v in kwargs.items()})
        with (BANK / (task + ".log")).open("w") as f:
            return subprocess.Popen(
                [sys.executable, "-Bu", __file__, task],
                env=env,
                stdout=f,
                stderr=subprocess.STDOUT,
            )

    def ok(proc):
        if proc.wait():
            raise RuntimeError(
                f"Fallo en {proc.args[-1]}. Revisar el registro de la etapa."
            )

    if create:
        initial()
        a = run("pintar", NCPU=8)
        b = run("base", NCPU=8)
        c = run("observar", WORKERS=3)
        ok(a)
        d = run("luces", WORKERS=4)
        e = run("temprana", WORKERS=4)
        ok(c)
        ok(run("lectores"))
        for proc in (b, d, e):
            ok(proc)
    else:
        # Permite retomar las fases independientes tras presentar las tablas.
        assert (BANK / "replica-previo.json").is_file()
    for task in ["tablas", "preparar", "inferir", "referencia"]:
        ok(run(task, TORCH_THREADS=1 if task == "inferir" else 2))
    e = run("entrada")
    for task in ["previa", "predecir", "sellar", "baseline"]:
        ok(run(task, TORCH_THREADS=2))
    ok(e)
    seal = BANK / "sello.json"
    meta = json.loads(seal.read_text())
    assert meta["hands"] == 100 and meta["films"] == 600
    for k, v in meta["sha256"].items():
        assert entrada78.digest(ROOT / k) == v
    paths = [
        seal,
        ROOT / "entrada" / (GROUP + ".npz"),
        *(ROOT / (GROUP + s) for s in (".json", ".0.npy", ".1.npy")),
    ]
    check = {str(p.relative_to(ROOT)): entrada78.digest(p) for p in paths}
    (BANK / "intermedios79.json").write_text(json.dumps(check, indent=2) + "\n")
    print("Confirmación preparada y verificada.", flush=True)


def dispatch(task):
    custom = {
        "entrada": sensors,
        "baseline": baseline,
        "crear": lambda: orchestrate(True),
        "finalizar": lambda: orchestrate(False),
    }
    if task in custom:
        if __name__ == "__main__":
            custom[task]()
        return
    if task == "inicial":
        if __name__ == "__main__":
            initial()
    else:
        b = setup()
        b.__name__ = __name__
        b.lanzar(task)


if __name__ in ("__main__", "__mp_main__"):
    dispatch(sys.argv[1] if len(sys.argv) > 1 else "")
