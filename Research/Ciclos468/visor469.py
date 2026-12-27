"""Crea una demostración local con 18 registros sintéticos históricos, sin red."""

import base64, json
import numpy as np
import cv2
from evaluar469 import HERE, rows
from mapas468 import OLD


def record(r):
    with np.load(OLD / (r["key"] + ".npz"), allow_pickle=False) as data:
        image = base64.b64encode(cv2.imencode(".png", data["rest"])[1]).decode()
    detail = r["local"]["detail"]
    zones = r["surface"]["zones"]
    area = {}
    for d, z in zip(detail, zones, strict=True):
        assert d["id"] == z["id"]
        area[d["id"]] = dict(
            xy=d["xy"], curve=z["curve"], time=d["time"], reason=d["reason"]
        )
    return dict(
        seed=r["seed"],
        T=r["T"],
        limit=r["limit"],
        image=image,
        area=area,
        **{
            k: r["local"][k]
            for k in [
                "time",
                "vote",
                "crossed",
                "valid",
                "score",
                "reason",
                "stable",
                "low",
                "high",
            ]
        },
    )


def main():
    items = {
        f"{r['seed']}_{r['case']}_{r['crf']}": record(r)
        for r in rows()
        if r["seed"] in (31024006, 31023008, 31025012) and r["case"] != "nula"
    }
    assert len(items) == 18
    html = (HERE / "visor469.template").read_text()
    (HERE / "Relojes469.html").write_text(
        html.replace("/*REGISTROS*/", json.dumps(items, allow_nan=False))
    )


if __name__ == "__main__":
    main()
