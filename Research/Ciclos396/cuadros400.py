"""Inspección descriptiva posterior al sello de cinco parejas, sin recalcular el lector."""

import base64
import json
from pathlib import Path

import cv2

from banco400 import ROOT
from metricas400 import read
from verificar396 import digest

HERE = Path(__file__).resolve().parent
CASES = [
    (
        30601009,
        "doble",
        1,
        "Falsa alarma frente a 376",
        "La película que se detiene en el 89,9 % recibe 6,86 s. La que cruza de verdad recibe 6,94 s. Las primeras diferencias codificadas aparecen al llegar al T90. El reloj se adelantó 0,93 s en la recuperación y dio una cifra falsa en la detención.",
    ),
    (
        30602014,
        "doble",
        1,
        "Rescate por concordancia regional",
        "La película con recuperación obtiene una cifra con error de 0,04 s. El control con la misma luz y movimiento queda sin cifra. Es una sola mano.",
    ),
    (
        30601012,
        "hill",
        0,
        "Nueva detección prolongada",
        "El modelo acierta el lado de 8 s y rechaza el control. La probabilidad de evento en el control queda a menos de medio punto porcentual del umbral de 90 % que exige esta vía. El margen es estrecho.",
    ),
    (
        30602011,
        "doble",
        0,
        "Dos respuestas prolongadas",
        "Ambas películas recibieron la misma categoría. Solo una cruza. La primera diferencia aparece a los 9,60 s y deja tres décimas de segundo hasta el cierre de la ventana.",
    ),
    (
        30601018,
        "hill",
        0,
        "Dos películas indistinguibles",
        "La compresión dejó exactamente los mismos píxeles en toda la película. El modelo se abstuvo en los dos casos. Las curvas del simulador sí eran distintas.",
    ),
]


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
    pairs = json.loads((HERE / "Pixeles400b.json").read_text())["pairs"]
    scenes = []
    for seed, family, motion, title, desc in CASES:
        (p,) = [
            p
            for p in pairs
            if p["seed"] == seed
            and p["family"] == family
            and p["motion"] == motion
            and p["light"] == "estable"
        ]
        t = round(p["T"] * 30)
        indices = sorted(
            {
                0,
                15,
                60,
                120,
                150,
                180,
                210,
                240,
                255,
                270,
                285,
                291,
                297,
                t,
                t - 1,
                t + 1,
                p["firstDifferentFrame"] or t,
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
        (HERE / "cuadros400.html.in")
        .read_text()
        .replace("__DATA__", json.dumps(scenes, ensure_ascii=False))
    )
    (HERE / "Cuadros400.html").write_text(html)


if __name__ == "__main__":
    main()
