"""Multiple native MP4 checks, grouped by hand. First event inherited from old archive."""

import csv, json
import torch
import cv2 as cv
from modelo77 import TEST
from rasgos77 import HOME, HERE
from inferir77 import sha
from conservar77 import LectorConservador77


def verify_clips():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = LectorConservador77()
    token = {"t90": 1.2}
    assert not reader.enabled and reader.medir(None, None, previo=token) is token
    inputs = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    checks = []
    for g in TEST:
        for name in ["examen", "replica"]:
            subset = [r for r in inputs if r["group"] == g and r["name"] == name]
            source = {
                r["key"]: r
                for r in json.loads((HOME / "series" / f"{g}-{name}.json").read_text())
            }
            selected = [r for r in subset if r["77_seconds"] and not r["76_seconds"]]
            for key in ("76_valid", "76_fp"):
                selected += [r for r in subset if r[key] == "True"][:2]
            selected += [
                r
                for r in subset
                if r["profile"] == "True" and not r["T"] and not r["77_seconds"]
            ][:2]
            for r in selected:
                path = HOME / g / name / "clips" / (r["key"] + ".mp4")
                meta = json.loads((path.parents[1] / (r["seed"] + ".json")).read_text())
                assert sha(path) == next(z["sha"] for z in meta if z["key"] == r["key"])
                row = reader.analizar(path, previo=source[r["key"]]["first"])
                err = {}
                for k, out in [
                    ("76", "previous76"),
                    ("77", "full77"),
                    ("SoloAdmision", "event"),
                ]:
                    expected = r[k + "_seconds"]
                    assert bool(row[out]) == bool(expected), (r["key"], k)
                    if expected:
                        e = abs(float(expected) - row[out]["t90"])
                        assert e < 1 / 30, (r["key"], k, e)
                        err[k] = e
                checks.append(dict(key=r["key"], group=g, name=name, diff=err))
                print(len(checks), checks[-1], flush=True)
    assert len(checks) >= 12
    (HERE / "RelecturaConservadora.json").write_text(json.dumps(checks, indent=1))


if __name__ == "__main__":
    verify_clips()
