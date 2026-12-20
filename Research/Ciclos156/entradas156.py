"""Auditoría de compatibilidad de material público previo. Sin exportar imágenes o etiquetas."""

from pathlib import Path
import hashlib, json
import cv2 as cv
from atlas80 import decode, segment

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "work"
LOCAL = ROOT.parents[1] / "build/ciclos156"


def available():
    allowed = {
        json.loads(line)["id"]
        for line in (ROOT.parent / "Segmenta/final/publicos.jsonl")
        .read_text()
        .splitlines()
    }
    seen = set()
    for src in ("evidence2", "finger", "full"):
        files = (
            sorted((WORK / src).glob("*"))
            if src != "full"
            else [WORK / src / f"P{i}.mp4" for i in range(1, 31)]
        )
        for p in files:
            if src != "full" and p.stem not in allowed:
                continue
            if not p.is_file() or p.suffix.lower() not in (".mp4", ".mov", ".webm"):
                continue
            key = hashlib.sha256(p.read_bytes()).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            yield p, src, key


def inspect(p):
    stream = cv.VideoCapture(str(p))
    ok, frame = stream.read()
    fps = stream.get(cv.CAP_PROP_FPS)
    duration = stream.get(cv.CAP_PROP_FRAME_COUNT) / fps if fps else None
    stream.release()
    if not ok:
        return dict(reason="sin imagen")
    h, w = frame.shape[:2]
    info = dict(width=w, height=h, duration=duration)
    try:
        t, x = decode(p)
        s = segment(t, x)
        info["reason"] = s if isinstance(s, str) else "segmentado"
    except ValueError as e:
        info["reason"] = str(e)
    return info


if __name__ == "__main__":
    from collections import Counter

    rows = [dict(src=src, sha=sha, **inspect(p)) for p, src, sha in available()]
    print(len(rows), Counter(r["reason"] for r in rows))
    (LOCAL / "fuentes.json").write_text(json.dumps(rows))
