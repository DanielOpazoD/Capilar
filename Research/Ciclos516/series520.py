"""Extraer exclusivamente predicciones individuales y verificar alineación."""

import json, sys
import numpy as np
from rutas520 import HERE, WORK
from evidencia495 import write
from politica502 import decide
from visibilidad512 import assess

TAGS = ("desarrollo", "examen", "replica", "extra")


def source():
    previous = WORK.parent / "ciclos504"
    old = iter(json.loads((previous / "historia.json").read_text()))
    for num in (486, 492, 498, 504, 510, 516):
        root = WORK.parent / f"ciclos{num}"
        for tag in TAGS if num != 516 else ("desarrollo",):
            if num >= 504:
                from observar490 import wait

                wait(root / f"red{tag}.json")

                def read(k):
                    return json.loads((root / f"{k}{tag}.json").read_text())

                rows = iter(
                    [
                        decide(dict(r, neural=n))
                        for r, n in zip(read("base"), read("red"), strict=True)
                    ]
                )
            else:
                rows = old
            meta = json.loads((root / f"lector{tag}.json").read_text())
            with np.load(root / f"signals{tag}.npz", allow_pickle=False) as z:
                for item, x in zip(meta, z["x"], strict=True):
                    r = next(rows)
                    assert (
                        r["tag"] == tag
                        and item["key"] == r["key"]
                        and r["seed"] <= 31064008
                    )
                    yield dict(r, visible=assess(x)), x
            if num >= 504:
                assert next(rows, None) is None
    assert next(old, None) is None


def main():
    import torch
    from observar490 import wait
    from inferir512 import predict
    from inferir517 import predict as geo
    from zonas516 import predict as zones
    from politica514 import decide as prior, classify

    torch.set_num_threads(1)
    wait(HERE / "nube/Nube.json")
    if "--historia" in sys.argv:
        data = list(source())
        assert len(data) == 3744
        x = np.stack([x for _, x in data])
        pred = predict(x)
        more = geo(x)
        print("redes", flush=True)

        def one(r, x, s, g):
            q = prior(dict(r, seq=s, geo=g, zones=zones(x)))
            q["514R"] = classify(q, revision=False)[0]
            return q

        write(
            WORK / "pred517.json",
            [one(r, x, s, g) for (r, x), s, g in zip(data, pred, more, strict=True)],
        )
    else:
        for tag in TAGS:
            wait(WORK / f"lector{tag}.json")
            with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as z:
                seq = predict(z["x"])
                write(WORK / f"geo{tag}.json", geo(z["x"]))
            write(WORK / f"secuencia{tag}.json", seq)
            print(tag, len(seq), flush=True)


if __name__ == "__main__":
    main()
