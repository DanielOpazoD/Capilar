"""Auditoría de los prefijos decodificados. Ningún fotograma entra en los resultados públicos."""

import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import cv2 as cv

from banco344 import SETS, B
from tejido343 import HERE


def check(r):
    path = B / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    try:
        n = round(r["start"] * 30)
        assert round(cap.get(cv.CAP_PROP_FRAME_COUNT)) == n + 301
        assert abs(cap.get(cv.CAP_PROP_FPS) - 30) < 1e-6
        d = sha256()
        for _ in range(n + 1):
            ok, frame = cap.read()
            assert ok
            d.update(frame)
        return d.hexdigest()
    finally:
        cap.release()


def audit(rows):
    assert [r["case"] for r in rows] == [
        "llega",
        "llega",
        "detenida",
        "detenida",
        "nula",
    ]
    assert [r["light"] == "base" for r in rows] == [False, True, False, True, False]
    assert len({r["key"] for r in rows}) == 5
    assert len({r["seed"] for r in rows}) == 1
    assert len({r["raw"] for r in rows}) == 3
    assert rows[0]["T"] == rows[1]["T"] and all(r["T"] is None for r in rows[2:])
    for i in (0, 2):
        assert rows[i]["raw"] == rows[i + 1]["raw"]
        assert rows[i]["latent"] == rows[i + 1]["latent"]
        assert rows[i]["ideal"] == rows[i + 1]["ideal"]
    assert min(rows[2]["latent"]) > 0.1 and max(rows[4]["latent"]) == 0
    digests = [check(r) for r in rows]
    # Las nulas no comparten necesariamente el aspecto del contacto.
    assert len(set(digests[:4])) == 1
    return digests[0]


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Habilitar aserciones")
    seen = set()
    report = {}
    photos = set()
    with ProcessPoolExecutor(2) as pool:
        for tag, seeds in SETS.items():
            rows = json.loads((B / (tag + ".json")).read_text())
            assert len(rows) == len(seeds) * 5
            assert not seen.intersection(seeds)
            seen.update(seeds)
            digests = list(
                pool.map(audit, [rows[i : i + 5] for i in range(0, len(rows), 5)])
            )
            assert len(set(digests)) == len(seeds) and not photos.intersection(digests)
            photos.update(digests)
            first = rows[::5]
            report[tag] = {
                "hands": len(seeds),
                "videos": len(rows),
                "uniquePrefixes": len(digests),
                "gloves": sum(r["glove"] for r in first),
                "light": Counter(r["light"] for r in first),
                "crf": Counter(r["crf"] for r in first),
                "family": Counter(r["family"] for r in first),
                "band": Counter(r["band"] for r in first),
            }
            print(tag, len(rows), flush=True)
    with (HERE.parent / "Ciclos336/Tomas340.csv").open() as f:
        assert not seen.intersection(int(r["seed"]) for r in csv.DictReader(f))
    (HERE / "Auditoria344.json").write_text(json.dumps(report, indent=2) + "\n")
