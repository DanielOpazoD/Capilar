"""Señales por toma, excluyendo el desenlace y todos los identificadores de la inferencia."""

from hashlib import sha256
import json
import sys
import numpy as np
from rutas496 import HERE, WORK, HISTORY
import incertidumbre495 as calibration
import ventanas492, persistencia496
from politica490 import reader as original, timing, follows
from correccion486 import versions
from especificidad490 import central

INPUT = "valid origin 478R trajectory recenter stability local clock long boundary deep gapEnd slopeEnd gap8 opt occlusion fixed stationary surface".split()
META = "tag seed key sha pair crf glove neighbor motion light case T start limit family contrast 448 454 460 466 466S 472R".split()
FROZEN = "ventanas492.py persistencia496.py evidencia495.py train494.py inferir493.py incertidumbre495.py".split()


def hashes():
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in FROZEN}


def prior(r):
    versions(r)
    r["489T"] = timing(r)
    r["490"], r["reason490"] = original(r)
    r["centro"] = central(r)
    r["windows"] = ventanas492.predict(r)
    r["tissue"] = persistencia496.predict(r)
    r["tracked"] = follows(r)
    return r


def enrich(r, model):
    v = prior({k: r[k] for k in INPUT})
    v["dual"] = model
    v.update({k: r[k] for k in META})
    return v


def collect(tag, base):
    import inferir493

    signatures = hashes()
    items = json.loads((base / f"lector{tag}.json").read_text())
    with np.load(base / f"signals{tag}.npz", allow_pickle=False) as z:
        model = inferir493.predict(z["x"])
    rows = [enrich(r, p) for r, p in zip(items, model, strict=True)]
    assert hashes() == signatures
    return rows


def write(file, data):
    tmp = file.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False) + "\n")
    tmp.replace(file)


def calibrate():
    old = []
    for t in ("desarrollo", "examen", "replica", "extra"):
        old.extend(collect(t, HISTORY))
        print("histórico", t, len(old), flush=True)
    assert len(old) == 1008
    params = calibration.fit(old)
    params["hashes"] = hashes()
    write(calibration.PATH, params)
    for r in old:
        r["risk"] = calibration.predict(r, params)
    write(WORK / "historico.json", old)
    print("Calibración", params["limits"], params["margin"])


def prepare(tag):
    from observar490 import wait

    wait(WORK / f"lector{tag}.json")
    p = calibration.load()
    assert p["hashes"] == hashes()
    rows = collect(tag, WORK)
    for r in rows:
        r["risk"] = calibration.predict(r, p)
    write(WORK / f"evidencia{tag}.json", dict(hashes=hashes(), rows=rows))
    print("evidencia", tag, len(rows), flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    for tag in sys.argv[1:]:
        if tag == "calibrar":
            calibrate()
        else:
            prepare(tag)
