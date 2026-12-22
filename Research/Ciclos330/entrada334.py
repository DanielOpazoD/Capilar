"""Transformación de una película en observaciones. La referencia no ve etiquetas."""

import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from extraer314 import init
from lector316 import batch

from senal331 import BUILD, optical


def prepare(path):
    import torch
    from atlas181 import detail
    from color247 import obs
    from contraste248 import summary
    from datos186 import transform
    from estado import state
    from lector232 import analyze as video
    from lector244 import batch as old
    from local142 import registered
    from preparar245 import inputs, previous
    from verde240 import profile

    torch.set_num_threads(1)
    r = video(Path(path))
    absent = None
    if "checks232" not in r:
        return absent
    raw, start = registered(Path(path))
    if raw is None:
        return absent
    raw = raw[None].astype("e")
    a = dict(
        **inputs([r]),
        x=transform(detail(raw)),
        geom=np.array([True]),
        start=np.array([start]),
    )
    v = profile(raw, a["base"])
    p = previous(a)
    b = old(a, v, p)[0]
    tick = b["244"]
    fields, aux = obs(raw)
    a.update(
        pred244=np.array([bool(tick)]),
        date244=np.array([tick["t90"]]) if tick else a["base"],
        q238=p["tests"],
        green=v["margin"],
        quality=v["available"],
        fields=fields,
        aux=aux,
        risks244=np.array([b["riesgos"]]),
    )
    a = state(a, summary(raw))
    return optical(a), batch(a, raw, [Path(path)])[0]


def work(spec):
    path, sha = spec
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    file = BUILD / "reto" / "entradas" / (path.stem + ".npz")
    if not file.is_file():
        obs = prepare(path)
        prior = {"244": None, "316": None}
        a = {}
        if obs is not None:
            a, old = obs
            prior = {k: old[k] for k in prior}
        temp = file.with_suffix(".tmp.npz")
        np.savez(temp, **a, prior=json.dumps(prior, allow_nan=False), sha=sha)
        temp.replace(file)
    return path.stem


if __name__ == "__main__":
    from sello328 import verify

    verify()
    home = BUILD / "reto"
    (home / "entradas").mkdir(exist_ok=True)
    until = time.monotonic() + 1250
    while not (home / "manifiesto.json").is_file():
        if time.monotonic() > until:
            raise TimeoutError("Falta el manifiesto")
        time.sleep(3)
    rows = json.loads((home / "manifiesto.json").read_text())
    assert len({r["key"] for r in rows}) == len(rows) == 192
    with ProcessPoolExecutor(6, initializer=init) as pool:
        for i, key in enumerate(
            pool.map(
                work, [(home / "clips" / (r["key"] + ".mp4"), r["sha"]) for r in rows]
            ),
            1,
        ):
            if i % 12 == 0:
                print(i, key, flush=True)
    verify()
