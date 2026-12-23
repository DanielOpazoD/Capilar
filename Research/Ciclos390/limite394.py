"""Comparador visual de cuadros de cuatro MP4 simulados del banco de integridad."""

import base64
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent


def generate():
    import cv2
    import numpy as np

    from banco390 import ROOT

    cv2.setNumThreads(1)
    twin = json.loads((HERE / "Banco390.json").read_text())["duplicates"][0]["scenes"][
        0
    ]
    meta = json.loads((ROOT / "meta" / (str(twin["seed"]) + ".json")).read_text())
    selected = [
        r for r in meta if all(twin[k] == r[k] for k in ("family", "motion", "light"))
    ]
    assert len(selected) == 4
    frame_ids = [
        15,
        60,
        120,
        165,
        180,
        195,
        202,
        210,
        217,
        221,
        225,
        232,
        240,
        247,
        255,
        262,
        270,
        277,
        285,
        292,
    ]
    bundle = {"seed": twin["seed"], "frames": frame_ids, "series": {}}
    for r in selected:
        tag = str(r["crf"]) + r["case"]
        path = ROOT / "clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        capture = cv2.VideoCapture(str(path))
        assert abs(capture.get(5) - 30) < 1e-6
        data = []
        origin = round(r["start"] * 30)
        for i in range(origin + max(frame_ids) + 1):
            ok, frame = capture.read()
            assert ok and frame.shape == (256, 144, 3)
            if i - origin in frame_ids:
                ok, buf = cv2.imencode(".png", frame, [cv2.IMWRITE_PNG_COMPRESSION, 3])
                assert ok and np.array_equal(frame, cv2.imdecode(buf, cv2.IMREAD_COLOR))
                data.append(base64.b64encode(buf.tobytes()).decode())
        capture.release()
        assert len(data) == len(frame_ids)
        bundle["series"][tag] = {
            "frames": data,
            "sha": r["sha"],
            "target": r["latent"],
            "key": r["key"],
        }
    stored = bundle["series"]
    assert stored["28llega"]["frames"] == stored["28detenida"]["frames"]
    assert stored["28llega"]["sha"] == stored["28detenida"]["sha"]
    del stored["28detenida"]["frames"]
    assert stored["18llega"]["frames"][-1] != stored["18detenida"]["frames"][-1]
    report = json.loads((HERE / "Pixeles390.json").read_text())["summary"]["crf"]
    for crf in ("18", "28"):
        bundle[crf] = [report[crf]["sameUntilHalf"], report[crf]["n"]]
    return bundle


if __name__ == "__main__":
    content = json.dumps(generate(), separators=(",", ":"), allow_nan=False)
    (HERE / "Limite394.html").write_text(
        (HERE / "limite394.html.in").read_text().replace("__SAMPLES__", content)
    )
