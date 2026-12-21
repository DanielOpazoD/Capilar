"""Prueba de prefijo idéntico y distintas colas. Intervención sobre observaciones, no sobre la referencia."""

import numpy as np
from bancos168 import ROOT, read, write
from campo168 import profiles
from reconstruir168 import temporal, AXIS
from inferir170 import infer


def splice(positive, negative, last):
    # La última ventana de la parte inicial acaba 125 ms después del centro.
    n = int((AXIS + 0.125 <= last).sum())
    assert 1 < n < 38
    batch = np.repeat(positive[None], 4, axis=0)
    batch[1, n:] = negative[n:]
    batch[2, n:] = positive[n - 1]
    batch[3, n:] = negative[n:]
    t = np.linspace(0, 1, 38 - n)
    for j in [178, 185, *range(192, 244, 4)]:
        batch[3, n:, j : j + 3] += t[:, None] * np.array([0.10, 0.04, -0.04])
    np.testing.assert_array_equal(batch[:, :n], np.repeat(positive[None, :n], 4, 0))
    return batch, n


def stress(x, control, limit):
    batch, n = splice(x, control, limit)
    r = infer(batch)
    # Prohibido usar información futura en el recorrido de avance.
    errors = {
        k: float(np.max(abs(r[k][:, :, :n] - r[k][0, :, :n])))
        for k in ("instant", "sustain", "now")
    }
    assert max(errors.values()) < 0.001
    diff = np.abs(r["level"][:, :, :n] - r["level"][0, :, :n])
    t = temporal(r)
    return dict(
        windows=n,
        until=float(AXIS[n - 1] + 0.125),
        maxDifference=errors,
        retroChange=float(diff.max()),
        variants=[
            dict(
                name=key,
                causal=t["causal"][j].tolist(),
                posterior=t["when"][j].tolist(),
                cross=t["p"][j].tolist(),
                level=r["level"][j, 1::2].mean(0).tolist(),
            )
            for j, key in enumerate(["original", "detención", "estática", "deriva"])
        ],
    )


def run():
    import torch
    import campo168
    from lector172 import Reader

    torch.set_num_threads(1)
    reader = Reader()
    prev = ROOT.parents[1] / "build/ciclos162"
    cases = []
    path = prev / "estres/reto"
    campo168.CACHE = prev
    rows, x, *_ = profiles("estres")
    x[:, :, :172] = 0
    for seed, slot, limit in [(8000074, 4, 5.9333333), (8000076, 0, 9.9)]:
        items = [
            next(r for r in rows if r["seed"] == seed and r["slot"] == k)
            for k in (slot, slot + 1)
        ]
        result = [reader.analyze(path / "clips" / (r["key"] + ".mp4")) for r in items]
        p, q = [x[r["idx"]] for r in items]
        record = dict(
            seed=seed,
            slot=slot,
            T=items[0]["T"],
            videos=result,
            contrast=stress(p, q, min(limit, 7.5)),
        )
        if seed == 8000076:
            assert result[0] == result[1]
            record["rgb"] = [
                reader.analyze(prev / "gemelos" / f"{i}.mp4", True) for i in range(2)
            ]
        cases.append(record)
    old = ROOT.parent / "Ciclos156/r161/ParejasFalsos.json"
    drift = [
        dict(
            mode=r["mode"],
            **reader.analyze(
                prev.parent / "ciclos156/161/prueba/clips" / (r["key"] + ".mp4")
            ),
        )
        for r in read(old)
    ]
    write(ROOT / "r168/Regresion.json", dict(twins=cases, drift=drift))
    print(
        [[a["reason"] for a in row["videos"]] for row in cases],
        [r["reason"] for r in drift],
    )


if __name__ == "__main__":
    run()
