"""Precalcular únicamente sensores y relojes 136 y 154 desde los MP4 sin consultar etiquetas."""

import hashlib, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from datos180 import W

WORK = W / "contraste"


def process(clip):
    import torch, cv2
    from lector142 import review, optical
    from local142 import registered
    from anatomia163 import inspect
    from lector154 import Reader

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    target = WORK / "registro" / (clip.stem + ".npz")
    digest = hashlib.sha256(clip.read_bytes()).hexdigest()
    if target.exists():
        with np.load(target) as f:
            assert f["digest"].item() == digest
        return
    raw, start = registered(clip)
    if raw is None:
        np.savez(target, digest=digest, reason="sin seguimiento")
        return
    geom = inspect(clip)
    if not geom or not geom["accepted"]:
        np.savez(target, digest=digest, reason="geometría")
        return
    starts, old, repeated = review(clip)
    if not np.array_equal(raw, repeated) or abs(start - starts[0]) > 1e-6:
        raise ValueError("no reproducible")
    strict = Reader().analyze(clip)["event"]
    x = optical(raw[None])[0]
    x[:, :178] = 0
    np.savez(
        target,
        digest=digest,
        reason="ok",
        onset=float(start),
        raw=raw,
        x=x,
        g=strict["t90"] if strict else 0.0,
        h=float(old["previousDate"][0]) if old["previous"][0] else 0.0,
    )


if __name__ == "__main__":
    (WORK / "registro").mkdir(exist_ok=True)
    seen = set()
    limit = time.monotonic() + 600
    with ProcessPoolExecutor(4) as pool:
        while len(seen) < 192:
            if time.monotonic() > limit:
                raise TimeoutError
            new = sorted(
                f.stem
                for f in (WORK / "raw").glob("*.npz")
                if f.stem not in seen and ".tmp" not in f.stem
            )
            if not new:
                time.sleep(3)
                continue
            list(pool.map(process, [WORK / "reto/clips" / (k + ".mp4") for k in new]))
            seen.update(new)
            print(len(seen), flush=True)
