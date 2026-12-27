"""Pareja simulada seleccionada tras la prueba. No contiene grabaciones humanas."""

import csv, json, shutil, hashlib
from pathlib import Path
import numpy as np
import banco74
from banco72 import fields

HERE = Path(__file__).resolve().parent


def export(dest=HERE):
    src = HERE.parents[1] / "build" / "r78" / "replica78" / "examen"
    seed = 3610006
    cases = json.loads((src / f"{seed}.json").read_text())
    table = {r["key"]: r for r in csv.DictReader((HERE / "Comparacion.csv").open())}
    out = []
    for i, (cfg, h, _, _) in enumerate(banco74.series("examen", seed)):
        if i not in (2, 3):
            continue
        meta = cases[i]
        key = meta["key"]
        r = table[key]
        assert meta["key"] == cfg["key"] and cfg["goal"] == meta["T"]
        movie = src / "clips" / (key + ".mp4")
        assert hashlib.sha256(movie.read_bytes()).hexdigest() == meta["sha"]
        time = np.arange(-round(cfg["start"] * 30), 301) / 30
        d = fields(h, cfg, time)[3][-301:]
        name = "Cruce.mp4" if i == 2 else "Detencion.mp4"
        shutil.copy(movie, dest / name)
        out.append(
            dict(
                key=key,
                file=name,
                sha=meta["sha"],
                onset=meta["start"],
                T=meta["T"],
                time79=float(r["79_seconds"]) if r["79_seconds"] else None,
                fraction=np.round(100 * (1 - d), 3).tolist(),
            )
        )
    assert (
        out[0]["T"]
        and out[1]["T"] is None
        and out[0]["time79"]
        and not out[1]["time79"]
    )
    assert out[0]["onset"] == out[1]["onset"] == 5.0
    cfg, h, _, _ = list(banco74.series("examen", seed))[2]
    case = next(
        r
        for r in json.loads((HERE / "Rebote.json").read_text())
        if r["key"] == cfg["key"]
    )
    for scale, name in [(0.5, "Mitad.mp4"), (0.0, "SinRebote.mp4")]:
        variant = case["variants"][str(scale)]
        movie = (
            HERE.parents[1]
            / "build"
            / "r79"
            / "rebote"
            / str(scale)
            / (cfg["key"] + ".mp4")
        )
        assert hashlib.sha256(movie.read_bytes()).hexdigest() == variant["sha"]
        d = fields(h, dict(cfg, flare=cfg["flare"] * scale), time)[3][-301:]
        shutil.copy(movie, dest / name)
        out.append(
            dict(
                out[0],
                file=name,
                sha=variant["sha"],
                time79=variant["t"],
                fraction=np.round(100 * (1 - d), 3).tolist(),
            )
        )
    (dest / "Ejemplo.json").write_text(json.dumps(out, indent=1))
    print([(a["file"], a["T"], max(a["fraction"]), a["fraction"][-1]) for a in out])


if __name__ == "__main__":
    export()
