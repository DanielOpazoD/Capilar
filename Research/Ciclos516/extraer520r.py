"""Extracción por película con el lector anterior intacto. No se consultan etiquetas."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from rutas520 import WORK
import json, time
import numpy as np
from banco520r import b

DEST = WORK / "individualR"


def one(item):
    import torch, cv2
    from cuadros390 import reuse
    from video496 import extract

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    key, digest = item
    p = b.ROOT / "clips" / (key + ".mp4")
    assert sha256(p.read_bytes()).hexdigest() == digest
    out = DEST / (key + ".npz")
    if out.exists():
        with np.load(out, allow_pickle=False) as z:
            assert z["sha"].item() == digest
        return
    with reuse():
        features, raw = extract(p)
    tmp = DEST / (key + ".partial.npz")
    np.savez(
        tmp,
        x=raw if raw is not None else np.array([]),
        sha=digest,
        features=json.dumps(features, allow_nan=False),
    )
    tmp.replace(out)


if __name__ == "__main__":
    from lector520 import verify

    verify()
    DEST.mkdir(exist_ok=True)
    futures = []
    with ProcessPoolExecutor(9) as pool:
        for tag in ("examen", "replica", "extra"):
            for seed in b.GROUPS[tag]:
                p = b.ROOT / f"meta/{seed}.json"
                for _ in range(300):
                    if p.is_file() and p.stat().st_size:
                        break
                    time.sleep(2)
                pairs = [(r["key"], r["sha"]) for r in json.loads(p.read_text())]
                futures.extend(pool.submit(one, q) for q in pairs)
        assert len(futures) == 216
        for i, v in enumerate(as_completed(futures), 1):
            v.result()
            if not i % 9:
                print(i, flush=True)
