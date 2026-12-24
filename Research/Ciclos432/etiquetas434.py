"""Extracción retrospectiva de diferencias YUV en los 15 cuadros desde el T90 simulado."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build"
BANKS = tuple(range(400, 431, 6))
FILE = HERE / "Etiquetas434.json"


def rows(n):
    assert n in BANKS
    folder = HERE.parent / f"Ciclos{n - 4}"
    with (folder / f"Evaluacion{n}.csv").open() as stream:
        cases = list(csv.DictReader(stream))
    pairs = json.loads((folder / f"Pixeles{n}b.json").read_text())["pairs"]
    assert len(cases) == 960 and len(pairs) == 384
    return cases, pairs


def frames(n, r, i):
    import av

    path = BUILD / f"ciclos{n - 4}" / "banco" / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    with av.open(str(path)) as src:
        stream = src.streams.video[0]
        stream.cctx.thread_count = 1
        assert stream.average_rate == 30
        src.seek(int(i / (30 * stream.time_base)), stream=stream, backward=True)
        out = []
        for frame in src.decode(stream):
            pos = frame.pts * frame.time_base * 30
            if pos < i:
                continue
            assert pos == i + len(out) and frame.format.name == "yuv420p"
            out.append(frame.to_ndarray())
            if len(out) == 15:
                break
        assert len(out) == 15
        return np.stack(out)


def extract(args):
    n, a, b, p = args
    assert a["T"] and b["case"] == "detenida"
    assert all(
        a[k] == b[k] for k in ("seed", "family", "light", "motion", "crf", "start")
    )
    i = round(float(a["start"]) * 30) + round(float(a["T"]) * 30)
    d = np.abs(frames(n, a, i).astype(np.int16) - frames(n, b, i))
    h = d.shape[1] * 2 // 3
    output = [
        int((d.max(axis=(1, 2)) > 0).sum()),
        float((d[:, :h] > 0).mean()),
        float((d[:, h:] > 0).mean()),
        int(d.max()),
    ]
    if n == 430:
        assert output == [
            p["afterT90"][k] for k in ("frames", "changedY", "changedUV", "peak")
        ]
    return a["key"], output


def main():
    all_results = {}
    with ProcessPoolExecutor(2) as pool:
        for n in reversed(BANKS):
            cases, pairs = rows(n)
            index = {r["key"]: r for r in cases}
            labels = dict(
                pool.map(
                    extract,
                    ((n, index[p["key"]], index[p["control"]], p) for p in pairs),
                    chunksize=8,
                )
            )
            assert len(labels) == 384
            print(n, len(labels), sum(not a[0] for a in labels.values()), flush=True)
            all_results[str(n)] = labels
    FILE.write_text(json.dumps(all_results, sort_keys=True, indent=1) + "\n")


if __name__ == "__main__":
    main()
