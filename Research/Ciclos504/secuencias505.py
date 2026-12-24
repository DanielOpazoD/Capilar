"""Preparación independiente. Las tres series nuevas se puntúan tras el sello."""

import json
import sys
import numpy as np
from rutas508 import HERE, WORK
from evidencia495 import write
from preparar508 import TAGS
from observar490 import wait


def run():
    import torch
    from inferir505 import predict

    torch.set_num_threads(1)
    wait(HERE / "nube/Nube.json")
    for num in (486, 492, 498, 504):
        w = WORK.parent / f"ciclos{num}"
        result = []
        for tag in TAGS:
            if num == 504:
                wait(w / f"lector{tag}.json")
            with np.load(w / f"signals{tag}.npz", allow_pickle=False) as z:
                data = predict(z["x"])
            if num == 504:
                write(WORK / f"secuencia{tag}.json", data)
            else:
                result.extend(data)
            print(num, tag, len(data), flush=True)
        if num != 504:
            write(WORK / f"pred{num}.json", result)


def history():
    from politica502 import decide
    from memoria504 import predict

    a = WORK.parent / "ciclos492"
    rows = []
    for num in (486, 492, 498):
        w = WORK.parent / f"ciclos{num}"
        if num == 486:
            items = json.loads((a / "historico.json").read_text())
            source = [r for tag in TAGS for r in items if r["tag"] == tag]
        elif num == 492:
            source = [
                r
                for tag in TAGS
                for r in json.loads((a / f"evidencia{tag}.json").read_text())["rows"]
            ]
        else:
            source = [
                r
                for tag in TAGS
                for r in json.loads((w / f"base{tag}.json").read_text())
            ]
        if num == 486:
            index = {
                r["key"]: r
                for r in json.loads(
                    (WORK.parent / "ciclos498/historico.json").read_text()
                )
            }
        network = (
            [index[r["key"]]["neural"] for r in source]
            if num != 498
            else [
                r
                for tag in TAGS
                for r in json.loads((w / f"red{tag}.json").read_text())
            ]
        )
        from politica496 import decide as original

        for r, n in zip(source, network, strict=True):
            original(r)
            r["neural"] = n
            decide(r)
            r["memory"] = predict(r)
            rows.append(r)
        assert [r["key"] for r in source] == [
            r["key"]
            for tag in TAGS
            for r in json.loads((w / f"lector{tag}.json").read_text())
        ]
        print(num, len(rows), flush=True)
    assert len(rows) == 2664
    write(WORK / "historia.json", rows)


if __name__ == "__main__":
    (history if "--historia" in sys.argv else run)()
