"""Calibración exploratoria cerrada en el historial y las ocho manos de desarrollo."""

import json
from functools import lru_cache
from rutas508 import HERE, WORK

FILE = HERE / "Desarrollo507.json"


@lru_cache(maxsize=1)
def limit():
    return json.loads(FILE.read_text())["threshold"]


def rows():
    import numpy as np
    from soporte507 import support
    from politica502 import decide
    from memoria504 import predict

    def read(p):
        return json.loads(p.read_text())

    history = iter(read(WORK / "historia.json"))
    for num in (486, 492, 498, 504):
        w = WORK.parent / f"ciclos{num}"
        dev = num == 504
        if dev:
            predictions = read(w / "secuenciadesarrollo.json")
            active = iter(
                [
                    decide(dict(r, neural=n))
                    for r, n in zip(
                        read(w / "basedesarrollo.json"),
                        read(w / "reddesarrollo.json"),
                        strict=True,
                    )
                ]
            )
        else:
            predictions = read(WORK / f"pred{num}.json")
            active = history
        seq = iter(predictions)
        for tag in (
            ("desarrollo",) if dev else ("desarrollo", "examen", "replica", "extra")
        ):
            with np.load(w / f"signals{tag}.npz", allow_pickle=False) as z:
                for x, q in zip(z["x"], read(w / f"lector{tag}.json"), strict=True):
                    r = next(active)
                    assert r["tag"] == tag and q["key"] == r["key"]
                    assert r["seed"] <= 31053008 and (not dev or r["seed"] >= 31053001)
                    yield dict(r, visible=support(x), memory=predict(r), seq=next(seq))
        assert next(seq, None) is None
        if dev:
            assert next(active, None) is None
    assert next(history, None) is None


def calibrate():
    from politica507 import trial, decide, OMIT
    from metricas508 import measures

    items = list(rows())
    assert len(items) == 2736
    negatives = {}
    for r in items:
        s = trial(r)
        if (r["T"] or 0) < 8 and s is not None:
            negatives[r["seed"]] = max(s, negatives.get(r["seed"], 0))
    high = max(negatives.values(), default=0)
    threshold = max(0.75, high)
    for r in items:
        decide(r, True, threshold)
    result = dict(
        threshold=threshold,
        highestNegative=high,
        eligibleNegativeHands=len(negatives),
        hands=len({r["seed"] for r in items}),
    )
    for name, sub in (
        ("historico", items[:-72]),
        ("ocho", items[-72:]),
        ("total", items),
    ):
        result[name] = {k: measures(sub, k) for k in ("496", "502", "508", *OMIT)}
        for k in ("496", "508"):
            d = result[name][k]
            print(
                name,
                k,
                *[
                    d[v]
                    for v in "anyPositive useful new_fp new_alarma new_corta new_fuera newMAE".split()
                ],
            )
    print(threshold, high, len(negatives))
    FILE.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    calibrate()
