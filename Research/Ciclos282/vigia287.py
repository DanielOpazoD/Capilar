"""Prueba exploratoria posterior. No se modifica el lector sellado ni su examen."""

import numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys, subprocess, tempfile
from metricas287 import ROOT, read, compare
from examen287 import store


def flag(signal):
    if signal is None:
        return False
    z = np.array(signal)
    # Al menos tres esquinas deben cambiar más de 3 % en el mismo sentido.
    return bool(max(sum(z > np.log(1.03)), sum(z < -np.log(1.03))) >= 3)


def monitor(path, onset):
    import cv2

    if onset is None:
        return None
    cv2.setNumThreads(1)
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)
    if not cap.isOpened():
        cap = cv2.VideoCapture(str(path))
    assert cap.isOpened()
    fps = cap.get(cv2.CAP_PROP_FPS)
    samples = []
    for center in (0.75, 9.25):
        cap.set(cv2.CAP_PROP_POS_FRAMES, round((onset + center) * fps) - 5)
        window = []
        for _ in range(11):
            ok, img = cap.read()
            if not ok:
                break
            h, w = img.shape[:2]
            a, b = h // 8, w // 8
            corners = np.stack([img[:a, :b], img[-a:, :b], img[:a, -b:], img[-a:, -b:]])
            rgb = np.median(corners, axis=(1, 2))
            window.append(np.log((rgb[:, 2] + 1) / (rgb[:, 1] + 1)))
        samples.append(window)
    cap.release()
    if min(map(len, samples)) < 6:
        return None
    return (np.median(samples[1], 0) - np.median(samples[0], 0)).tolist()


def measure(pair):
    from rutas282 import T

    r, change = pair
    (path,) = (T / "confirmacion/banco/estres").glob("*/clips/" + r["key"] + ".mp4")
    out = dict(key=r["key"], original=monitor(path, r.get("origin")))
    if change:
        for k, m in [("neutral", 0), ("ramp", 0.04)]:
            with tempfile.TemporaryDirectory(dir=T) as temp:
                f = Path(temp) / "clip.mp4"
                slope = f"{m}*clip((T-{r['start']})/9.9,0,1)"
                expr = f"format=gbrp,geq=r='r(X,Y)*(1+{slope})':g='g(X,Y)*(1-{slope})':b='b(X,Y)',format=yuv420p"
                subprocess.run(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-loglevel",
                        "error",
                        "-threads",
                        "1",
                        "-i",
                        str(path),
                        "-filter_threads",
                        "1",
                        "-vf",
                        expr,
                        "-an",
                        "-c:v",
                        "libx264",
                        "-crf",
                        "14",
                        "-threads",
                        "1",
                        str(f),
                    ],
                    check=True,
                )
                # Si hay una emisión usar su origen. El resto se alinea con el registro del video original.
                out[k] = monitor(
                    f, (change[k]["286"] or {}).get("onset", r.get("origin"))
                )
    return out


def audit():
    v = read(ROOT / "lecturas/Restres.json")
    changes = {a["key"]: a for a in read(ROOT / "Deriva287.json")}
    if "--generar" in sys.argv:
        with ProcessPoolExecutor(6) as pool:
            results = list(pool.map(measure, [(r, changes.get(r["key"])) for r in v]))
        store("Esquinas287.json", results)
    data = {r["key"]: r for r in read(ROOT / "Esquinas287.json")}
    assert len(data) == len(v) == 384 and len(changes) == 48
    flagged = [r for r in v if flag(data[r["key"]]["original"])]
    result = dict(
        videos=len(v),
        missing=sum(r["original"] is None for r in data.values()),
        marked=len(flagged),
        wouldVeto=sum(bool(r["286"]) for r in flagged),
        wouldLoseHits=sum(int(compare(r, "286")[0] < 0.5) for r in flagged),
    )
    for k in ["neutral", "ramp"]:
        marked = [r for r in changes.values() if flag(data[r["key"]][k])]
        result[k] = dict(
            marked=len(marked),
            false=sum(bool(r[k]["286"]) for r in changes.values()),
            markedFalse=sum(bool(r[k]["286"]) for r in marked),
            missing=sum(data[r["key"]][k] is None for r in changes.values()),
        )
    store("Vigia287.json", result)
    print(result)


if __name__ == "__main__":
    audit()
