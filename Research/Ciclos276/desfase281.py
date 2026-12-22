"""Localizar el sesgo del tiempo tras la evaluación, sin reajustar el lector."""

import json
import numpy as np
from comparar281 import groups
from contraste281 import pairs
from metricas281 import ROOT, read, compare


def study():
    curves = {v["a"]["key"]: v for v in read(ROOT / "Curvas.json")}
    result = []
    for rows, name in zip(groups()[:2], ["Gemelos281.csv", "GemelosConfirmacion.csv"]):
        for a, b, r in pairs(rows, name):
            if not a["280"] or a["key"] not in curves:
                continue
            p = curves[a["key"]]
            dt = a["280"]["onset"] - a["start"]
            t = a["280"]["t90"]
            frame_time = t + dt
            e, fp = compare(a, "280")
            assert not fp and abs(dt - p["a"]["offset"]) < 1e-5
            # Las curvas guardadas tienen una muestra por cuarto de segundo.
            grid = 0.5 + np.arange(38) * 0.25

            def value(k, x):
                return (
                    float(np.interp(x, grid, p["a"][k]) / 100)
                    if grid[0] <= x <= grid[-1]
                    else None
                )

            result.append(
                dict(
                    id=p["id"],
                    bank=p["bank"],
                    hand=p["hand"],
                    duration=t,
                    true=a["T"],
                    onsetError=dt,
                    frameTime=frame_time,
                    signed=t - a["T"],
                    endError=frame_time - a["T"],
                    miss=bool(e >= 0.5),
                    additional=not a["244"],
                    firstPixel=float(r["pixelSeconds"]) if r["pixelSeconds"] else None,
                    actual=value("signal", frame_time),
                    optical=value("measured", t),
                    neural=value("neural", t),
                )
            )

    def counts(v):
        return dict(
            n=len(v),
            hands=len(set(z["hand"] for z in v)),
            early=sum(z["signed"] <= -0.5 for z in v),
            stillMiss=sum(abs(z["endError"]) >= 0.5 for z in v),
            noPixelYet=sum(
                z["firstPixel"] is not None and z["frameTime"] < z["firstPixel"]
                for z in v
            ),
            medianStart=float(np.median([abs(z["onsetError"]) for z in v]))
            if v
            else None,
            medianEnd=float(np.median([abs(z["endError"]) for z in v])) if v else None,
        )

    return dict(
        all=counts(result),
        errors=counts([z for z in result if z["miss"]]),
        recovered=counts([z for z in result if z["additional"]]),
        cases=result,
    )


if __name__ == "__main__":
    d = study()
    p = ROOT / "Desfase.json"
    if not p.exists():
        p.write_text(json.dumps(d, indent=1, allow_nan=False) + "\n")
    assert read(p) == d
    print(d["all"], d["errors"])
    for v in d["cases"]:
        if v["additional"]:
            print(v)
