"""Análisis de sensibilidad. Se compara el mismo lector sin cambiar parámetros."""

import hashlib
import numpy as np
from comparar197 import table, ROOT, read
from diagnostico197 import dates


def score(rows):
    assert len(rows) == len(set(r["sha"] for r in rows)) == 144
    groups = {}
    for k in ["base", "exposicion", "tejido"]:
        subset = [r for r in rows if r["group"] == k]
        assert len(subset) == 48
        valid = [r for r in subset if r["T"] is not None and "predictions" in r]
        errors = abs(dates(valid)[:, 4] - np.array([r["T"] for r in valid]))
        groups[k] = dict(
            versions=table(subset),
            usable=len(valid),
            mae=float(errors.mean()),
            hits=int((errors < 0.5).sum()),
        )
    pairs = {}
    for k in ("exposicion", "tejido"):
        a = {r["seed"]: r for r in rows if r["group"] == "base" and r["T"] is not None}
        b = {r["seed"]: r for r in rows if r["group"] == k and r["T"] is not None}
        assert a.keys() == b.keys() and len(a) == 24
        assert all(
            a[i]["T"] == b[i]["T"]
            and a[i]["start"] == b[i]["start"]
            and a[i]["arm"] == b[i]["arm"]
            for i in a
        )
        seeds = [i for i in a if "predictions" in a[i] and "predictions" in b[i]]

        def err(d):
            return abs(
                dates([d[i] for i in seeds])[:, 4]
                - np.array([d[i]["T"] for i in seeds])
            )

        delta = err(b) - err(a)
        pairs[k] = dict(
            n=len(delta),
            less=int((delta < 0).sum()),
            delta=float(delta.mean()),
            median=float(np.median(delta)),
        )
    return dict(groups=groups, pairs=pairs)


def generate():
    from datos192 import W, write
    from lector196 import process
    from sello196 import verify
    import torch

    verify()
    torch.set_num_threads(1)
    work = W / "contraste"
    rows = read(work / "Manifiesto.json")
    samples = []
    for r in rows:
        clip = work / "reto/clips" / (r["key"] + ".mp4")
        assert hashlib.sha256(clip.read_bytes()).hexdigest() == r["sha"]
        with np.load(work / "registro" / (r["key"] + ".npz")) as f:
            assert f["digest"].item() == r["sha"]
            if f["reason"].item() == "ok":
                samples.append((r, [f[k] for k in ("raw", "x", "h", "g", "onset")]))
            else:
                from comparar197 import KEYS

                r.update(dict.fromkeys(KEYS))
    for start in range(0, len(samples), 48):
        rr, items = zip(*samples[start : start + 48])
        out = process(*(np.stack(col) for col in zip(*items)))
        for r, p in zip(rr, out, strict=True):
            r.update(
                {
                    k: v
                    for k, v in p.items()
                    if k
                    in (
                        "178",
                        "182",
                        "190",
                        "196",
                        "sinCurvas",
                        "sinConfianza",
                        "predictions",
                    )
                }
            )
    verify()
    write(ROOT / "Contraste.json", dict(summary=score(rows), rows=rows))


if __name__ == "__main__":
    import sys

    if "--generar" in sys.argv:
        assert not (ROOT / "Contraste.json").exists()
        generate()
    data = read(ROOT / "Contraste.json")
    assert score(data["rows"]) == data["summary"]
    for name, t in data["summary"]["groups"].items():
        print(name, t["usable"], t["mae"], t["hits"], t["versions"]["196"])
    print(data["summary"]["pairs"])
