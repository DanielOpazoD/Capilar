"""Auditar compatibilidad en la lista pública de desarrollo. No hay etiquetas de T90."""

from collections import Counter
from pathlib import Path
import subprocess, tempfile, sys, json
from prefijos219 import decode, capture
from cierres219 import point
from rutas216 import T, ROOT, write
import torch
import numpy as np
import cv2 as cv


def probe(p):
    try:
        data = decode(p)
        out = point(capture(data))
        result = dict(
            reason=out.get("reason", "con trayectoria"),
            windows=out["n"],
            emitted=bool(out["219"]),
        )
        if out["n"]:
            # Destruir el retorno de color reteniendo el primer cuadro posterior visible.
            t, x, a, f = [arr.copy() for arr in data]
            stop = out["start219"] + 0.46
            for time, image in [(t, x), (a, f)]:
                j = int(np.searchsorted(time, stop))
                image[j:] = image[j]
            negative = point(capture((t, x, a, f)))
            result["frozen"] = bool(negative["219"])
        return result
    except (ValueError, cv.error) as exc:
        return dict(
            reason=str(exc) if isinstance(exc, ValueError) else "decodificador",
            windows=0,
            emitted=False,
        )


def compare(p):
    orig = probe(p)
    rows = [orig]
    if orig["reason"] == "formato vertical":
        return rows
    with tempfile.TemporaryDirectory(dir=T) as home:
        for crf in (17, 35):
            dest = Path(home) / "clip.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-y",
                    "-v",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(p),
                    "-t",
                    "40",
                    "-an",
                    "-map_metadata",
                    "-1",
                    "-vf",
                    "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                    "-c:v",
                    "libx264",
                    "-threads",
                    "2",
                    "-preset",
                    "veryfast",
                    "-pix_fmt",
                    "yuv420p",
                    "-crf",
                    str(crf),
                    "-fps_mode",
                    "vfr",
                    str(dest),
                ],
                check=True,
            )
            rows.append(probe(dest))
    return rows


def saved(item):
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    i, path, key = item
    target = T / "compatibilidad" / (key + ".json")
    if not target.exists():
        a = compare(path)
        write(target, a)
    else:
        a = json.loads(target.read_text())
    print(i + 1, a, flush=True)
    return a


if __name__ == "__main__":
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    if len(sys.argv) > 1:
        print(compare(Path(sys.argv[1])))
    else:
        from entradas156 import available

        from concurrent.futures import ProcessPoolExecutor

        (T / "compatibilidad").mkdir(exist_ok=True)
        jobs = [(i, p, k) for i, (p, src, k) in enumerate(available())]
        with ProcessPoolExecutor(3) as pool:
            rows = list(pool.map(saved, jobs))
        assert len(rows) == 70

        def summary(group):
            return dict(
                n=len(group),
                reason=dict(Counter(r["reason"] for r in group)),
                emits=sum(r["emitted"] for r in group),
                frozenTested=sum("frozen" in r for r in group),
                frozenEmits=sum(r.get("frozen", False) for r in group),
            )

        fit = [r for r in rows if len(r) == 3]
        out = dict(
            total=summary([r[0] for r in rows]),
            paired=[summary(g) for g in zip(*fit)],
            changed=[
                sum(r[0]["reason"] != r[i]["reason"] for r in fit) for i in (1, 2)
            ],
        )
        print(out)
        write(ROOT / "Publicos.json", out)
