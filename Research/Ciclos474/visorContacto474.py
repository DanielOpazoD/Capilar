"""Ejemplos históricos del banco sintético 472, guardados para abrir sin red."""

from base64 import b64encode
import json
from hashlib import sha256

import numpy as np
import cv2 as cv
from lote474 import HERE, OLD, WORK, rows
from contacto474 import decode, TIMES, observe


def encode(img):
    return b64encode(cv.imencode(".png", img[:164])[1]).decode("ascii")


def main():
    cv.setNumThreads(1)
    data = []
    contact = json.loads((WORK / "contacto472examen.json").read_text())
    for r in rows(472, "examen"):
        if r["seed"] not in (31028052, 31028041) or r["crf"] != 0:
            continue
        a = contact[r["key"]]
        path = OLD / "banco/clips" / (r["key"] + ".mp4")
        assert sha256(path.read_bytes()).hexdigest() == r["sha"]
        rest, frames = decode(path, r["origin"])
        anchor = r["center"]["anchor"]
        assert observe(rest, frames, np.asarray(anchor, "f")) == a
        with np.load(OLD / f"verdad/{r['seed']}.npz") as ref:
            target = ref["atlas"][0].tolist()
        data.append(
            dict(
                seed=r["seed"],
                case=r["case"],
                t=r["T"],
                read=(r["472"] or {}).get("t"),
                a=a,
                target=target,
                anchor=anchor,
                images=[encode(rest)] + [encode(frame) for frame in frames],
            )
        )
    assert len(data) == 6
    data.sort(
        key=lambda r: (-r["seed"], ["nula", "llega", "detenida"].index(r["case"]))
    )
    html = (HERE / "contacto474.template").read_text()
    (HERE / "Contacto474.html").write_text(
        html.replace("DATA474", json.dumps(data, allow_nan=False)).replace(
            "TIMES474", json.dumps(TIMES.tolist())
        )
    )


if __name__ == "__main__":
    main()
