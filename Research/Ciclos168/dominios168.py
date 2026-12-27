"""Tomar pares históricos con la misma semilla y los dos desenlaces por mano."""

import numpy as np
from bancos168 import ROOT, CACHE, read, write, sha
import campo168 as c


def capture(run, rgb):
    folder = ROOT.parents[1] / "build" / f"ciclos{run}"
    c.CACHE = folder / "codec" if rgb else folder
    rr, x, *_ = c.profiles("rgb0" if rgb else "estres")
    x[:, :, :172] = 0
    pairs = read(ROOT.parent / f"Ciclos{run}/r{run}/Codec.json")
    keys = [k for r in pairs for k in r["keys"]]
    assert len(set(keys)) == 192
    return {
        r["key"]: (r, x[r["idx"]])
        for r in rr
        if r["idx"] is not None and r["key"] in keys
    }


def generate():
    from bancos144 import stack

    d = stack("old")
    history = ROOT.parents[1] / "build/ciclos162/history.npz"
    with np.load(history) as h:
        assert np.array_equal(h["previous"], d["previous"])
        assert np.array_equal(h["t"], d["t"])
        print("desarrollo", len(h["previous"]), d["previousDate"].shape, flush=True)
    np.save(CACHE / "previous.npy", d["previousDate"])
    keys = []
    hands = []
    labels = []
    rgb = []
    mov = []
    sources = []
    for run in (150, 156, 162):
        a, b = capture(run, True), capture(run, False)
        for k in sorted(set(a) & set(b)):
            r, left = a[k]
            q, right = b[k]
            assert r["seed"] == q["seed"] and r["T"] == q["T"]
            hands.append(r["seed"])
            labels.append(r["T"] or -1)
            keys.append(k)
            sources.append(run)
            rgb.append(left)
            mov.append(right)
        print("parejas", run, len(a), len(b), len(set(a) & set(b)), flush=True)
    assert len(keys) == len(set(keys)) and not set(hands) & set(d["hand"])
    np.savez(
        CACHE / "domains.npz",
        rgb=rgb,
        mov=mov,
        t=labels,
        keys=keys,
        hands=hands,
        run=sources,
    )
    write(
        ROOT / "r168/Historico.json",
        dict(
            history=sha(history),
            keys=keys,
            hands=len(set(hands)),
            cross=sum(i > 0 for i in labels),
            pairs=len(keys),
        ),
    )


if __name__ == "__main__":
    generate()
