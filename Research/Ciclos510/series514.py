"""Extraer exclusivamente predicciones individuales y verificar alineación."""

import json, sys
import numpy as np
from rutas514 import HERE, WORK
from evidencia495 import write
from politica502 import decide
from visibilidad512 import assess

TAGS = ("desarrollo", "examen", "replica", "extra")


def source():
    previous = WORK.parent / "ciclos504"
    old = iter(json.loads((previous / "historia.json").read_text()))
    for num in (486, 492, 498, 504, 510):
        root = WORK.parent / f"ciclos{num}"
        for tag in TAGS if num != 510 else ("desarrollo",):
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
                        and r["seed"] <= 31057008
                    )
                    yield dict(r, visible=assess(x)), x
            if num >= 504:
                assert next(rows, None) is None
    assert next(old, None) is None


def main():
    import torch
    from observar490 import wait
    from inferir512 import predict

    torch.set_num_threads(1)
    wait(HERE / "nube/Nube.json")
    if "--historia" in sys.argv:
        data = list(source())
        assert len(data) == 3240
        pred = predict(np.stack([x for _, x in data]))
        write(
            WORK / "pred512.json",
            [dict(r, seq=s) for (r, _), s in zip(data, pred, strict=True)],
        )
    else:
        for tag in TAGS:
            wait(WORK / f"lector{tag}.json")
            with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as z:
                seq = predict(z["x"])
            write(WORK / f"secuencia{tag}.json", seq)
            print(tag, len(seq), flush=True)


if __name__ == "__main__":
    main()
