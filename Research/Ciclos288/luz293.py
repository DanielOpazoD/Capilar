"""Reprocesar los MP4 perturbados desde el seguimiento sin conocer su referencia."""

import json
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from rutas282 import T

from lector292 import analyze
from sello292 import ROOT, verify

CACHE = T.parent / "ciclos288/luz"


def run(job):
    key, start, arm = job
    target = CACHE / f"{key}-{arm}.json"
    if target.exists():
        return json.loads(target.read_text())
    (source,) = (T / "confirmacion/banco/estres").glob("*/clips/" + key + ".mp4")
    # El instante de referencia solo sirve para generar el estímulo.
    slope = f"{0 if arm == 'neutral' else 0.04}*clip((T-{start})/9.9,0,1)"
    if arm == "local":
        slope += "*exp(-5*((X/W-0.5)^2+(Y/H-0.5)^2))"
    expr = f"format=gbrp,geq=r='r(X,Y)*(1+{slope})':g='g(X,Y)*(1-{slope})':b='b(X,Y)',format=yuv420p"
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        f = Path(temp) / "video.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-threads",
                "1",
                "-i",
                str(source),
                "-filter_threads",
                "1",
                "-vf",
                expr,
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "14",
                "-threads",
                "1",
                str(f),
            ],
            check=True,
        )
        result = analyze(f)
    row = dict(key=key, arm=arm, **result)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, allow_nan=False))
    tmp.replace(target)
    return row


def main():
    verify()
    CACHE.mkdir(parents=True, exist_ok=True)
    rows = json.loads((ROOT.parent / "Ciclos282/lecturas/Restres.json").read_text())
    seeds = sorted({r["seed"] for r in rows})[:12]
    records = [r for r in rows if r["seed"] in seeds]
    assert len(records) == 96
    jobs = [
        (r["key"], r["start"], k) for k in ("neutral", "ramp", "local") for r in records
    ]
    with ProcessPoolExecutor(5) as pool:
        result = []
        for row in pool.map(run, jobs):
            result.append(row)
            if len(result) % 24 == 0:
                print("Copias", len(result), flush=True)
    verify()
    old = {
        r["key"]: r
        for r in json.loads((ROOT.parent / "Ciclos282/Deriva287.json").read_text())
    }
    for x in result:
        k = x["key"]
        if k in old and x["arm"] != "local":
            for v in ("244", "286"):
                assert bool(x[v]) == bool(old[k][x["arm"]][v])
    (ROOT / "Luz293.json").write_text(json.dumps(result, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
