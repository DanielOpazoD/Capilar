"""Banco independiente de 438–442 con intervenciones factoriales dentro de cada mano."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import ExitStack, contextmanager
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build" / "ciclos438" / "banco"
GROUPS = {
    "examen": range(31011001, 31011025),
    "replica": range(31012001, 31012025),
}


def cache(tag):
    if tag not in GROUPS:
        raise ValueError(tag)
    return ROOT / "prueba"


def inputs(tag):
    """Tres escenarios de luz, con las mismas posiciones que read(tag)."""
    import numpy as np

    with np.load(cache(tag) / f"inputs_{tag}.npz", allow_pickle=False) as f:
        return {k: (f[k + "_x"], f[k + "_v"]) for k in ("std", "minus", "plus")}


def profiles(tag):
    """Observaciones previas a las redes, cotejadas sin usar desenlaces."""
    import numpy as np

    rows = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
    digest = sha256("".join(r["key"] + r["sha"] for r in rows).encode()).hexdigest()
    with np.load(ROOT / f"perfil_{tag}.npz", allow_pickle=False) as f:
        assert f["proof"].item() == digest
        return {k: f[k] for k in f if k != "proof"}


def read(*tags):
    """Lectura para evaluación tras fijar el nuevo modelo. Incluye etiquetas."""
    result = []
    for tag in tags or GROUPS:
        cache(tag)
        rr = json.loads((ROOT / "prueba" / f"salida_{tag}.json").read_text())
        reference = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
        for r, w in zip(rr, reference, strict=True):
            assert r["tag"] == tag and r["key"] == w["key"] and r["sha"] == w["sha"]
        result.extend(rr)
    return result


def verify_identity():
    """Excluye solapamientos con las 16.424 observaciones y las 144 del desafío 406."""
    import csv

    fields = ("key", "seed", "sha")
    new = {name: set() for name in fields}
    for seeds in GROUPS.values():
        for seed in seeds:
            rr = json.loads((ROOT / f"meta/{seed}.json").read_text())
            assert len(rr) == 20
            for r in rr:
                assert int(r["seed"]) == seed
                for name in fields:
                    new[name].add(str(r[name]))
    assert len(new["key"]) == 960 and len(new["seed"]) == 48
    prior = Path(__file__).resolve().parent.parent
    for filename, n in (
        ("Ciclos366/Evaluacion370.csv", 4744),
        ("Ciclos366/Confirmacion370R.csv", 520),
        ("Ciclos372/Evaluacion376.csv", 840),
        ("Ciclos378/Evaluacion382.csv", 840),
        ("Ciclos384/Evaluacion388.csv", 840),
        ("Ciclos390/Evaluacion394.csv", 960),
        ("Ciclos396/Evaluacion400.csv", 960),
        ("Ciclos402/Evaluacion406.csv", 960),
        ("Ciclos408/Evaluacion412.csv", 960),
        ("Ciclos414/Evaluacion418.csv", 960),
        ("Ciclos420/Evaluacion424.csv", 960),
        ("Ciclos426/Evaluacion430.csv", 960),
        ("Ciclos432/Evaluacion436.csv", 960),
        ("Ciclos432/Confirmacion436R.csv", 960),
    ):
        with (prior / filename).open() as f:
            for i, old in enumerate(csv.DictReader(f), 1):
                assert all(old[k] not in new[k] for k in fields)
            assert i == n
    probes = json.loads((prior / "Ciclos402/Desafio406.json").read_text())
    assert len(probes) == 144
    assert all(str(r[k]) not in new[k] for k in fields for r in probes)


def design(seed):
    """Cuatro estratos de tiempo, cuatro topes y dos intensidades por estrato."""
    tag = next(k for k, v in GROUPS.items() if seed in v)
    j = seed - GROUPS[tag].start
    replica = int(tag == "replica")
    phase, cell = divmod(j, 4)
    # Calendario en cuadros a 30 Hz, más denso junto al corte, con bordes a 2, 8 y 8,5 s.
    frames = (
        (60, 68, 76, 88, 100, 112, 126, 138, 144, 154, 165, 176),
        (181, 182, 184, 187, 189, 192, 195, 197, 200, 203, 206, 208),
        (211, 217, 222, 226, 230, 232, 234, 235, 236, 237, 238, 239),
        (240, 241, 242, 243, 244, 245, 246, 247, 248, 250, 252, 255),
    )
    slot = 2 * ((5 * phase + cell + 2) % 6) + replica
    goal = frames[cell][slot] / 30
    limit = (0.12, 0.11, 0.105, 0.101)[(phase + cell + 2 * replica) % 4]
    amp = (1.1, 2.65)[int(phase in (0, 3, 4)) ^ (cell % 2) ^ replica]
    arm = (phase + 3 * cell + replica) % 4
    return tag, goal, limit, amp, arm


def factors(seed, family):
    """Un factor cambia dentro de cada familia. La otra ocupa el nivel fijo opuesto."""
    tag = design(seed)[0]
    phase, band = divmod(seed - GROUPS[tag].start, 4)
    assert family in ("hill", "doble", "nula")
    swap = int(tag == "replica")
    vary_light = (phase % 2) ^ (band % 2) ^ swap
    fixed = int(phase in (0, 1, 4)) ^ (band // 2) ^ int(family == "doble")
    if family == "nula":
        # Los controles sin señal reparten uniformemente las cuatro celdas por banda.
        # Variar movimiento con nivel de luz balanceado entre manos.
        vary_light = 0
    return tuple(
        (
            ("estable", "descenso")[v if vary_light else fixed],
            fixed if vary_light else v,
            crf,
        )
        for v in (0, 1)
        for crf in (18, 28)
    )


_fingerprints = {}


def digest_cached(path):
    """La caché pertenece al proceso y solo guarda SHA256 de ficheros históricos."""
    stat = path.stat()
    identity = (
        stat.st_dev,
        stat.st_ino,
        stat.st_size,
        stat.st_mtime_ns,
        stat.st_ctime_ns,
    )
    previous = _fingerprints.get(path)
    if previous is not None and previous[0] == identity:
        return previous[1]
    digest = sha256(path.read_bytes()).hexdigest()
    stat = path.stat()
    if identity != (
        stat.st_dev,
        stat.st_ino,
        stat.st_size,
        stat.st_mtime_ns,
        stat.st_ctime_ns,
    ):
        raise RuntimeError("Un archivo histórico cambió durante su lectura")
    _fingerprints[path] = (identity, digest)
    return digest


@contextmanager
def reuse_hashes():
    """Cada función verify sigue cotejando su manifiesto. Las películas se leen de nuevo."""
    from importlib import import_module
    from unittest.mock import patch

    with ExitStack() as stack:
        for version in (178, 184, 190, 196, 202, 208, 214, 220, 222, 226, 228, 232):
            module = import_module(f"sello{version}")
            stack.enter_context(patch.object(module, "digest", digest_cached))
        yield


def capture(job):
    import capturar354
    from cuadros390 import reuse

    capturar354.B = ROOT
    with reuse(), reuse_hashes():
        return capturar354.process(("base", job))


def parity():
    """Comprobar contra el lector sin acortar ninguna verificación de huellas."""
    import time
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    import capturar354
    import serie342
    from cuadros390 import reuse
    from sello232 import verify

    extract()
    verify()
    records = []
    with TemporaryDirectory(dir=ROOT) as folder:
        for index, slot in enumerate((0, 5, 10, 19)):
            seed = GROUPS["examen"][index]
            row = json.loads((ROOT / f"meta/{seed}.json").read_text())[slot]
            path = ROOT / "clips" / (row["key"] + ".mp4")
            durations = {}
            hashes = {}
            for version in (
                ("direct", "cached") if index % 2 == 0 else ("cached", "direct")
            ):
                base = Path(folder) / version
                (base / "base").mkdir(exist_ok=True, parents=True)
                with patch.object(serie342, "B", base):
                    start = time.process_time()
                    if version == "cached":
                        capture((path, row["sha"]))
                    else:
                        with reuse():
                            capturar354.process(("base", (path, row["sha"])))
                    durations[version] = time.process_time() - start
                    hashes[version] = sha256(
                        (base / "base" / (row["key"] + ".json")).read_bytes()
                    ).hexdigest()
            assert hashes["direct"] == hashes["cached"]
            records.append(
                {
                    "key": row["key"],
                    "sha": row["sha"],
                    "output": hashes,
                    "cpu": durations,
                }
            )
            print(index, durations, flush=True)
    verify()
    (ROOT / "parity.json").write_text(
        json.dumps(records, allow_nan=False, indent=2) + "\n"
    )


def make(seed):
    import subprocess
    from types import SimpleNamespace
    from unittest.mock import patch

    import banco69
    import numpy as np
    from banco323 import g
    from banco354 import curve
    from factorial362 import Branch

    dst = ROOT / f"meta/{seed}.json"
    if dst.exists():
        return seed
    tag, goal, limit, amp, arm = design(seed)
    first = GROUPS[tag].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, exposure81=1.0, crf=18)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    assert cfg["wave"] and cfg["fps"] == 30
    t = np.arange(-n, 301) / 30
    rows = []
    for family, case in [
        ("hill", "llega"),
        ("hill", "detenida"),
        ("doble", "llega"),
        ("doble", "detenida"),
        ("nula", "nula"),
    ]:
        conditions = factors(seed, family)
        stop = case == "detenida"
        r = dict(
            cfg,
            goal=goal if case == "llega" else None,
            virtual=goal,
            tissue81=amp,
            family=family,
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=limit if stop else 0,
        )
        if case == "nula":
            r.update(case="nulo", mode="nulo", law61="nulo", arm90=arm | 1)
        _, _, _, d, _ = curve(h, r, t)
        if stop:
            assert abs(d.min() - limit) < 1e-6 and d.min() > 0.1
        elif case == "nula":
            assert np.max(abs(d)) < 1e-6
        else:
            assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
        paths = {}
        for k in conditions:
            name = sha256(f"442.{seed}.{family}.{case}.{k}".encode()).hexdigest()[:24]
            paths[k] = ROOT / "clips" / (name + ".mp4")
        r["key"] = paths[conditions[0]].stem
        pipe = Branch(paths, h.rest.shape, n, seed, pos, tag="examen")
        pipe.rates = sorted({k[-1] for k in conditions})
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, ROOT / "clips", cam, curve)
        for k, path in paths.items():
            light, motion, crf = k
            assert pipe.feed[k].digest() == pipe.feed[light, motion, 46 - crf].digest()
            rows.append(
                {
                    "key": path.stem,
                    "seed": seed,
                    "slot": int(stop),
                    "match": 0,
                    "band": int(goal >= 6) + int(goal >= 7) + int(goal >= 8),
                    "family": family,
                    "light": light,
                    "motion": motion,
                    "crf": crf,
                    "contrast": amp,
                    "glove": bool(obs["glove"]),
                    "start": n / 30,
                    "T": r["goal"],
                    "limit": 1 - limit if stop else None,
                    "case": case,
                    "raw": pipe.raw.hexdigest(),
                    "feed": pipe.feed[k].hexdigest(),
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "latent": np.interp(0.5 + 0.25 * np.arange(38), t, d)
                    .round(7)
                    .tolist(),
                }
            )
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(dst)
    return seed


def renderer():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = ROOT
    s.init()


def extract():
    import capturar354

    capturar354.B = ROOT
    capturar354.init()


def activate():
    import banco366

    banco366.B = ROOT
    banco366.SETS = GROUPS


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren las comprobaciones de identidad")
    for folder in ("clips", "meta", "base", "fotos"):
        (ROOT / folder).mkdir(exist_ok=True, parents=True)
    mode = sys.argv[1]
    if mode == "render":
        with ProcessPoolExecutor(3, initializer=renderer) as pool:
            for tag, seeds in GROUPS.items():
                for k in pool.map(make, seeds):
                    print(k, flush=True)
    elif mode == "parity":
        parity()
    elif mode == "capture":
        import os

        import capturar354
        import serie342
        from sello232 import verify

        verify()
        # Se permite capturar en paralelo al renderizado. Cada mano se escribe
        # de forma atómica y cada proceso verifica el archivo antes de leerlo.
        serie342.B = ROOT
        serie342.SETS = GROUPS
        # Separar sesiones de color y procesos del lector histórico.
        with (
            ProcessPoolExecutor(
                int(os.getenv("CAP_COLOR", "1")), initializer=extract
            ) as color,
            ProcessPoolExecutor(
                int(os.getenv("CAP_CPU", "4")), initializer=extract
            ) as readers,
        ):
            for tag in GROUPS:
                jobs = []
                for job in serie342.jobs(tag):
                    jobs.append(color.submit(capturar354.process, ("fotos", job)))
                    jobs.append(readers.submit(capture, job))
                for i, f in enumerate(as_completed(jobs)):
                    f.result()
                    if i % 60 == 0:
                        print(tag, i, flush=True)
        verify_identity()
        verify()
    elif mode == "profiles":
        activate()
        import banco360
        import observabilidad360 as o
        import torch
        from explorar368 import render
        from intermedio368 import process
        from revision370 import verify

        verify()
        verify_identity()
        torch.set_num_threads(1)
        banco360.SETS = GROUPS
        o.B = ROOT
        with ProcessPoolExecutor(2, initializer=o.init) as pool:
            for tag in GROUPS:
                q = dict(pool.map(o.extract, o.jobs(tag)))
                (ROOT / f"calidad_{tag}.json").write_text(
                    json.dumps(q, allow_nan=False)
                )
                process(tag)
                render(tag)
                print(tag, "ok", flush=True)
    else:
        raise ValueError(mode)
