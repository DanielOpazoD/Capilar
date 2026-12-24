"""Releer una muestra predefinida y todas las colisiones desde los MP4, sin etiquetas."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import sys
import numpy as np
from rutas520 import WORK, HERE


def sample():
    import banco520 as b

    rows = [
        r
        for tag in ("examen", "replica", "extra")
        for seed in b.GROUPS[tag]
        for r in json.loads((b.ROOT / f"meta/{seed}.json").read_text())
    ]
    counts = Counter(r["sha"] for r in rows)
    # 9 archivos de la primera mano, 3 recuperaciones de la segunda y cada par idéntico.
    return [
        (r["key"], r["sha"])
        for r in rows
        if r["seed"] % 1000 == 1
        or (r["seed"] % 1000 == 2 and r["case"] == "llega")
        or counts[r["sha"]] > 1
    ]


def one(args):
    from video496 import extract
    from cuadros390 import reuse

    key, proof = args
    path = WORK / "banco/clips" / (key + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == proof
    with reuse():
        r, x = extract(path)
    result = WORK / "individual" / (key + ".npz")
    np.savez(
        result,
        proof=proof,
        record=json.dumps(r, allow_nan=False),
        x=x if x is not None else np.array([]),
    )
    return key


def run():
    (WORK / "individual").mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        for i, _ in enumerate(pool.map(one, sample()), 1):
            print(i, flush=True)


def check():
    import torch
    from lector520 import verify, interpret

    torch.set_num_threads(1)
    verify()
    records = {
        r["key"]: r
        for r in map(
            json.loads, (HERE / "Evaluacion520.jsonl").read_text().splitlines()
        )
    }
    out = []
    for key, proof in sample():
        with np.load(WORK / "individual" / (key + ".npz"), allow_pickle=False) as z:
            assert proof == z["proof"].item() == records[key]["sha"]
            r = interpret(
                json.loads(z["record"].item()), z["x"] if z["x"].size else None
            )
        old = records[key]
        assert r["reason520"] == old["reason520"], key
        delta = 0.0
        for m in ("478R", "489T", "490", "496", "502", "514R", "520"):
            a, b = r[m], old[m]
            assert bool(a) == bool(b) and (not a or a["side"] == b["side"]), (key, m)
            if a:
                delta = max(
                    delta, abs(a["at"] - b["at"]), abs((a["t"] or 0) - (b["t"] or 0))
                )
        err = max(
            abs(r[model][k] - old[model][k])
            for model in ("seq", "geo")
            for k in ("late", "event", "point", "before")
        )
        assert r["risk"]["options"] == old["risk"]["options"]
        out.append(
            dict(
                key=key,
                time=delta,
                signals=err,
                decision=r["520"],
                reason=r["reason520"],
            )
        )
    assert len(out) >= 36 and max(max(r["time"], r["signals"]) for r in out) < 1e-4
    (HERE / "Paridad520.json").write_text(
        json.dumps(
            dict(tested=len(out), cases=out),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )
    print(len(out), max(r["time"] for r in out), max(r["signals"] for r in out))


if __name__ == "__main__":
    if "--solo-verificar" not in sys.argv:
        run()
    if "--solo-extraer" not in sys.argv:
        check()
