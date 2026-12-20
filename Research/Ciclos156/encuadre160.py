"""Compatibilidad sin estimar tiempos en encuadres sin anatomía verificada."""

from collections import Counter
import json, numpy as np, torch
from entradas156 import available, cv, segment, ROOT, LOCAL
from atlas80 import points, run
from previo80 import engine


def fit(im):
    h, w = im.shape[:2]
    scale = min(144 / w, 256 / h)
    width, height = max(1, round(w * scale)), max(1, round(h * scale))
    left, top = (144 - width) // 2, (256 - height) // 2
    out = np.zeros((256, 144, 3), np.uint8)
    out[top : top + height, left : left + width] = cv.resize(
        im, (width, height), interpolation=cv.INTER_AREA
    )
    return out


def crop(im):
    h, w = im.shape[:2]
    width, height = min(w, round(h * 9 / 16)), min(h, round(w * 16 / 9))
    left, top = (w - width) // 2, (h - height) // 2
    return im[top : top + height, left : left + width]


def detail(t, frames):
    x = np.stack(frames)
    seg = segment(t, x)
    if isinstance(seg, str):
        return seg
    z, q = run(engine().tracker, x[seg["ids"]][None])
    p = points(t, x, seg, z[0], q[0])
    return p if isinstance(p, str) else "trayectoria candidata"


def test(p):
    stream = cv.VideoCapture(str(p), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    a, b, t = [], [], []
    try:
        while stream.isOpened():
            ok, im = stream.read()
            if not ok:
                break
            stamp = stream.get(cv.CAP_PROP_POS_MSEC) / 1000
            if not t:
                base = stamp
            stamp -= base
            if stamp >= 40:
                break
            if t and stamp <= t[-1]:
                return ["tiempo no creciente"] * 2
            if t and stamp - t[-1] < 0.03:
                continue
            t.append(stamp)
            for v, frame in [(a, fit(im)), (b, crop(im))]:
                v.append(cv.resize(frame, (48, 80), interpolation=cv.INTER_AREA))
    finally:
        stream.release()
    if len(t) < 8:
        return ["sin cuadros suficientes"] * 2
    return [detail(np.array(t), f) for f in [a, b]]


def main():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    rows = json.loads((LOCAL / "fuentes.json").read_text())
    by = {r["sha"]: r for r in rows}
    pairs = []
    for p, src, k in available():
        if "vertical" not in by[k]["reason"]:
            continue
        f = LOCAL / (k + ".position.json")
        if not f.exists():
            info = test(p)
            f.write_text(json.dumps(info))
        pairs.append(json.loads(f.read_text()))
        print(len(pairs), pairs[-1], flush=True)
    result = dict(
        total=len(rows),
        source=Counter(r["src"] for r in rows),
        base=Counter(r["reason"] for r in rows),
        incompatible=len(pairs),
        fit=Counter(f for f, c in pairs),
        crop=Counter(c for f, c in pairs),
        both=sum(f == c == "trayectoria candidata" for f, c in pairs),
    )
    (ROOT / "r160/Compatibilidad.json").write_text(
        json.dumps(result, indent=1, ensure_ascii=False) + "\n"
    )
    print(result)


if __name__ == "__main__":
    main()
