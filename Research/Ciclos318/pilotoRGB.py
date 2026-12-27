"""Estudio pareado de formato en 96 manos nuevas. No ajusta el algoritmo."""

import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parent
DEST = ROOT.parents[1] / "build/ciclos318/piloto"
FIRST = 27100001
SEEDS = range(FIRST, FIRST + 96)
TABLE = ROOT / "PilotoRGB.csv"
MODELS = ("244", "316", "322")


def initialize():
    import banco323 as b
    import sinperdida323 as loss

    loss.init()
    b.ARMS.update(examen=FIRST, frontera=FIRST + 10000)
    b.init("examen")


def work(seed):
    import subprocess

    import banco69

    import banco323 as b
    import sinperdida323 as loss
    from lector322 import analyze
    from rgb319 import mirror

    result = DEST / f"{seed}.json"
    if result.exists():
        return json.loads(result.read_text())
    g = b.g.base
    group = (seed - FIRST) // 12
    states = list(g.series(g.NAME, seed))
    h = states[0][1]
    g.sim.material(h, states[0][0])
    h.baseMaps = {}
    t = states[0][0]["goal"]
    arm = (int(2 * (t - 6)) + group) % 4
    out = []
    with TemporaryDirectory(dir=DEST) as tmp:
        folder = Path(tmp)
        loss.DEST = folder
        for j in (2 * arm, 2 * arm + 1):
            r = states[j][0]
            assert r["arm90"] == arm and (r["goal"] is None) == bool(j % 2)
            camera = g.sim.Shade(r, h)
            camera.refine = True
            key = r["key"]
            path = folder / (key + ".rgb")
            shim = SimpleNamespace(
                PIPE=subprocess.PIPE,
                Popen=lambda *a, target=path, **kw: mirror(target, *a, **kw),
            )
            with patch.object(banco69, "subprocess", shim):
                meta = g.paint(h, r, folder, camera, g.sim.fields)
            native = folder / (key + ".mp4")
            assert meta["sha256"] == sha256(native.read_bytes()).hexdigest()
            for kind, file in (("mp4", native), ("rgb", loss.lossless(key))):
                z = analyze(file)
                row = {
                    "key": key,
                    "format": kind,
                    "seed": seed,
                    "arm": arm,
                    "start": float(r["start"]),
                    "T": r["goal"],
                    "ceiling": r["ceiling"],
                    "crf": r["crf"],
                    "sha": sha256(file.read_bytes()).hexdigest(),
                    "raw": sha256(path.read_bytes()).hexdigest(),
                    "route": z["route"],
                }
                for m in MODELS:
                    for v in ("onset", "at", "t90"):
                        row[m + "_" + v] = (z[m] or {}).get(v)
                out.append(row)
    part = result.with_suffix(".part")
    part.write_text(json.dumps(out, allow_nan=False))
    part.replace(result)
    return out


def export():
    from sello322 import verify

    verify()
    DEST.mkdir(exist_ok=True)
    data = []
    with ProcessPoolExecutor(9, initializer=initialize) as pool:
        for i, records in enumerate(pool.map(work, SEEDS), 1):
            data.extend(records)
            if i % 8 == 0 or i == 1:
                print(i, flush=True)
    verify()
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, data[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def audit():
    from informe323 import compare, report

    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    with (ROOT / "Tomas323.csv").open() as f:
        assert not set(SEEDS).intersection(int(r["seed"]) for r in csv.DictReader(f))
    assert len(rows) == 384 and {int(r["seed"]) for r in rows} == set(SEEDS)
    for r in rows:
        for k in ("start", "T"):
            r[k] = float(r[k]) if r[k] else None
        for m in MODELS:
            r[m] = (
                {k: float(r[m + "_" + k]) for k in ("onset", "at", "t90")}
                if r[m + "_t90"]
                else None
            )
    a, b = rows[::2], rows[1::2]
    assert all(
        x["format"] == "mp4"
        and y["format"] == "rgb"
        and all(x[k] == y[k] for k in ("raw", "key", "T", "start", "arm", "seed"))
        for x, y in zip(a, b, strict=True)
    )
    assert all(
        x["seed"] == y["seed"] and 6 <= x["T"] < 8 and y["T"] is None
        for x, y in zip(a[::2], a[1::2], strict=True)
    )
    assert set(
        Counter((r["arm"], int((r["T"] - 6) * 2)) for r in a if r["T"]).values()
    ) == {6}
    out = {}
    for m in MODELS:
        u, v = (report(x, m) for x in (a, b))
        x, y = ([compare(r, m) for r in w] for w in (a, b))
        e, d = (np.array([t[0] for t in q]) for q in (x, y))
        common = np.isfinite(e + d)
        gained = (d < 0.5) & ~(e < 0.5)
        lost = (e < 0.5) & ~(d < 0.5)
        newFP = list(set(v["false"]) - set(u["false"]))
        newLarge = int(((d >= 1) & ~(e >= 1)).sum())
        out[m] = {
            "mp4": u,
            "rgb": v,
            "gained": int(gained.sum()),
            "lost": int(lost.sum()),
            "newFP": sorted(newFP),
            "newLarge": newLarge,
            "common": int(common.sum()),
            "pairedMAE": [
                float(j[common].mean()) if common.any() else None for j in (e, d)
            ],
            "meets": v["hit"] > u["hit"]
            and v["valid"] >= u["valid"]
            and v["mae"] < u["mae"]
            and not newFP
            and newLarge == 0,
        }
    (ROOT / "PilotoRGB.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out["322"])


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
