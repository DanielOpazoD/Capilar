"""Inspección descriptiva posterior al sello de parejas de distinta compresión, sin recalcular el lector."""

import base64
import json
from pathlib import Path

import cv2

from banco406 import ROOT
from metricas406 import read
from verificar402 import digest

HERE = Path(__file__).resolve().parent


def extract(row, indices):
    path = ROOT / "clips" / (row["key"] + ".mp4")
    assert digest(path) == row["sha"]
    start = round(float(row["start"]) * 30)
    cap = cv2.VideoCapture(str(path))
    frames = []
    try:
        assert cap.get(cv2.CAP_PROP_FPS) == 30
        for frame in range(start + max(indices) + 1):
            ok, img = cap.read()
            assert ok and img.shape in ((256, 144, 3), (192, 108, 3))
            if frame - start in indices:
                ok, buf = cv2.imencode(".png", img)
                assert ok
                frames.append(base64.b64encode(buf).decode())
    finally:
        cap.release()
    assert len(frames) == len(indices)
    result = {
        k: row[k]
        for k in (
            "final_side",
            "final_t",
            "conjunto_event",
            "decision",
            "Pshort",
            "Plong",
        )
    }
    return dict(result, frames=frames)


def main():
    cv2.setNumThreads(1)
    rows = {r["key"]: r for r in read()}
    pairs = json.loads((HERE / "Pixeles406b.json").read_text())["pairs"]
    scenes = []
    by_source = {}
    for pair in pairs:
        k = (pair["seed"], pair["family"], pair["light"], pair["motion"])
        by_source.setdefault(k, {})[pair["crf"]] = pair
    assert len(by_source) == 192 and all(set(g) == {18, 28} for g in by_source.values())

    def chosen(g):
        return [rows[g[n]["key"]]["stats"]["final"].get("useful", 0) for n in (18, 28)]

    def error(g):
        return [rows[g[n]["control"]]["stats"]["final"].get("fp", 0) for n in (18, 28)]

    used = set()
    examples = [
        ("Diferencia perdida", lambda g: g[28]["sameMovie"]),
        ("Falsa alarma", lambda g: any(error(g))),
        ("Acierto en una calidad", lambda g: sum(chosen(g)) == 1 and not any(error(g))),
        ("Dos velocidades", lambda g: g[18]["family"] == "doble" and g[18]["T"] >= 8),
    ]
    for name, match in examples:
        selected = next(
            ((k, g) for k, g in by_source.items() if k not in used and match(g)), None
        )
        if not selected:
            continue
        key, g = selected
        used.add(key)
        for crf in (18, 28):
            p = g[crf]
            title = f"{name} · CRF {crf}"
            first = p["firstDifferentFrame"]
            desc = (
                "Los píxeles YUV de la película entera coinciden."
                if first is None
                else f"La primera diferencia YUV aparece a los {first / 30:.2f} s.".replace(
                    ".", ",", 1
                )
            )
            desc += f" La escena usa luz {p['light']} y recuperación {p['family']}. "
            desc += (
                "El control produjo una falsa alarma."
                if rows[p["control"]]["final_side"]
                else "El programa se abstuvo en el control."
            )
            t = round(p["T"] * 30)
            indices = sorted(
                {
                    0,
                    15,
                    120,
                    180,
                    210,
                    240,
                    255,
                    270,
                    285,
                    297,
                    t,
                    t - 1,
                    t + 1,
                    first or t,
                }
            )
            scenes.append(
                dict(
                    p,
                    title=title,
                    desc=desc,
                    indices=indices,
                    items=[extract(rows[p[k]], indices) for k in ("key", "control")],
                )
            )
    html = (
        (HERE / "cuadros406.html.in")
        .read_text()
        .replace("__DATA__", json.dumps(scenes, ensure_ascii=False))
    )
    (HERE / "Cuadros406.html").write_text(html)


if __name__ == "__main__":
    main()
