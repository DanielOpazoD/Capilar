"""Contrafactual óptico. Dos tejidos distintos pueden producir idéntica radiancia RGB."""

from pathlib import Path
import json
import cv2 as cv
import numpy as np
from reposo463 import estimate
from pruebas463 import fixture


def construct(ceiling=False, illumination="ninguna"):
    s = fixture()
    y, x = np.mgrid[:256, :144]
    r = np.hypot(x - 72, y - 68)
    area = np.clip((16 - r) / 6, 0, 1)
    natural = 10 ** (-(s["times"] - 0.5) / 5)
    clamped = np.maximum(0.15, natural)
    deficit = clamped if ceiling else natural
    change = 0.17 * deficit[:, None, None] * area
    # Cambio cromático diferencial G y B respecto a R.
    # Un filtro local cancela exactamente el exceso del déficit bajo la huella.
    if illumination == "local":
        change += 0.17 * (natural - clamped)[:, None, None] * area
    elif illumination == "global":
        change += 0.17 * (natural - clamped)[:, None, None]
    elif illumination != "ninguna":
        raise ValueError(illumination)
    appearance = np.broadcast_to(s["rest"], s["frames"].shape).astype(float).copy()
    appearance[..., :2] *= np.exp(change[..., None])
    s["frames"] = np.rint(appearance).astype("u1")
    return s, deficit


def report():
    details = {}
    original = None
    for name, stopped, light in [
        ("completa", False, "ninguna"),
        ("detenida", True, "ninguna"),
        ("global", True, "global"),
        ("local", True, "local"),
    ]:
        s, d = construct(stopped, light)
        r = estimate(s)
        if original is None:
            original = s["frames"]
        details[name] = dict(
            equal=bool(np.array_equal(original, s["frames"])),
            trueEnd=float(d[-1]),
            **{
                k: r[k]
                for k in ("score", "strength", "time", "rawEnd", "end", "spread")
            },
        )
    assert details["local"]["equal"]
    assert details["completa"]["time"] == details["local"]["time"] is not None
    assert details["global"]["time"] is None and details["detenida"]["time"] is None
    return details


if __name__ == "__main__":
    cv.setNumThreads(1)
    print(json.dumps(report(), indent=2))
    Path(__file__).with_name("Limites463.json").write_text(
        json.dumps(report(), indent=2, allow_nan=False) + "\n"
    )
