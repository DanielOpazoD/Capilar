"""Volver a seguir el tejido en cada archivo, sin transferir el registro de otra compresión."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, time
import torch
import capturar82, datos

A = Path(__file__).resolve().parents[2] / "build/ciclos150"
labels = ["crf18", "hevc10", "rgb0"]
ids = range(7300001, 7300097)


def process(job):
    seed, label = job
    torch.set_num_threads(1)
    clip = json.loads((A / f"codec/{seed}.json").read_text())
    s = clip["slot"]
    rows = json.loads((A / f"estres/reto/{seed}.json").read_text())[s : s + 2]
    dest = A / "codec" / label
    capturar82.HOME = dest
    for d in ("raw", "reto"):
        (dest / d).mkdir(exist_ok=True, parents=True)
    for i, r in enumerate(rows):
        assert r["key"] == clip["keys"][i]
        r.update(sha=clip["variants"][label]["details"][i]["sha"], index82=i)
        capturar82.process((dest / (r["key"] + ".mp4"), r["sha"]))
    (dest / f"reto/{seed}.json").write_text(json.dumps(rows))
    return job


if __name__ == "__main__":
    from unittest.mock import patch

    todo = [(s, l) for s in ids for l in labels]
    with ProcessPoolExecutor(4) as pool:
        while todo:
            ready = [j for j in todo if (A / f"codec/{j[0]}.json").exists()]
            if not ready:
                time.sleep(5)
            for j in pool.map(process, ready):
                todo.remove(j)
                print(j, len(todo), flush=True)
    datos.CACHE = A / "codec"
    for l in labels:
        d = datos.CACHE / l
        (d / "ready.json").write_text("{}")
        with patch.object(datos, "read", lambda path: {l: {"reto": ids}}):
            datos.baseline(l)
