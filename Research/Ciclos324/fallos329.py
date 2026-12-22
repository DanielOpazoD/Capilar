"""Reconstrucción posterior de pares seleccionados por cambio de decisión y ambigüedad."""

import functools
import json
import operator
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build/ciclos324"
OUT = BUILD / "diagnostico"


def selected():
    for group in ("examen", "frontera"):
        data = json.loads((BUILD / "resultados" / (group + ".json")).read_text())
        for i in range(0, len(data), 2):
            rows = data[i : i + 2]
            if any(
                r["seed"] == 27200022
                and r["arm"] == "limpio"
                or bool(r["328"]) != bool(r["244"])
                for r in rows
            ):
                yield group, i, rows


def generate(spec):
    import rgb319 as rgb
    import sinperdida323 as loss

    import banco329 as b

    group, i, rows = spec
    seed = rows[0]["seed"]
    loss.init()
    b.init(group)
    rgb.DEST = loss.DEST = OUT
    g = b.g.base
    meta = json.loads((BUILD / group / "reto" / f"{seed}.json").read_text())
    seq = list(g.series(g.NAME, seed))
    h = seq[0][1]
    g.sim.material(h, seq[0][0])
    h.baseMaps = {}
    for j, r in enumerate(rows, i % 8):
        state = seq[j][0]
        assert r["key"] == meta[j]["key"] == state["key"]
        rgb.render(state, h, meta[j]["sha"])
        loss.lossless(r["key"])
    return seed


def measure(spec):
    from sinperdida323 import init

    from lector328 import analyze

    init()
    group, _, rows = spec
    out = []
    for r in rows:
        path = OUT / (r["key"] + ".rgb.mp4")
        raw = analyze(path)
        record = {
            k: r[k]
            for k in ("seed", "key", "T", "ceiling", "start", "arm", "glove", "crf")
        }
        record.update(
            group=group,
            rawSHA=sha256(path.with_suffix("").read_bytes()).hexdigest(),
            nativeSHA=sha256((OUT / (r["key"] + ".mp4")).read_bytes()).hexdigest(),
            native={k: r[k] for k in ("244", "316", "328", "route", "sensors")},
            rgb=raw,
        )
        out.append(record)
    return out


if __name__ == "__main__":
    from sello328 import verify

    verify()
    OUT.mkdir(exist_ok=True)
    paint = "--generar" in sys.argv
    with ProcessPoolExecutor(3) as pool:
        result = list(pool.map(generate if paint else measure, selected()))
    if not paint:
        rows = functools.reduce(operator.iadd, result, [])
        (HERE / "Fallos329.json").write_text(
            json.dumps(rows, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
        for r in rows:
            print(
                r["seed"],
                r["T"],
                [
                    (r[k]["route"], (r[k]["328"] or {}).get("t90"))
                    for k in ("native", "rgb")
                ],
            )
    else:
        print(result)
    verify()
