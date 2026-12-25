"""Reproducir todas las aperturas en películas recortadas sin etiquetas de respuesta."""

from pathlib import Path
import tempfile, json
import cv2 as cv
from banco532 import b
from lector532 import analyze
from rutas532 import HERE
import lector526
from video496 import extract
from cortos381 import analyze as old


def replay():
    rows = json.loads((HERE / "Evaluacion532.json").read_text())
    lector526.verify()
    out = []
    for i, r in enumerate(rows):
        if not (r["primary"] or r["backup"]):
            continue
        original = b.ROOT / "clips" / (r["key"] + ".mp4")
        meta = json.loads((b.ROOT / f"meta/{r['seed']}.json").read_text())
        start = next(m["start"] for m in meta if m["key"] == r["key"])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "corto.avi"
            a = cv.VideoCapture(str(original))
            lo = round((start - r["pre"]) * 30)
            hi = round((start + r["available"]) * 30)
            a.set(cv.CAP_PROP_POS_FRAMES, lo)
            w = cv.VideoWriter(
                str(path),
                cv.VideoWriter_fourcc(*"FFV1"),
                30,
                tuple(int(a.get(k)) for k in [3, 4]),
            )
            for _ in range(lo, hi + 1):
                ok, f = a.read()
                assert ok
                w.write(f)
            w.release()
            a.release()
            outcome = analyze(path, original if r["backup"] else None)
            prev = lector526.interpret(*extract(path))
            prev381 = old(path)
            out.append(
                dict(
                    index=i,
                    old381=prev381["estado"],
                    old526=prev["reason526"],
                    current=outcome["t90"],
                    expected=r["primary"] or r["backup"],
                )
            )
            print(out[-1], flush=True)
            assert (
                prev["526"] is None
                and prev381["t90_s"] is None
                and abs(outcome["t90"] - out[-1]["expected"]) < 0.0001
            )
    (HERE / "Paridad532.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    replay()
