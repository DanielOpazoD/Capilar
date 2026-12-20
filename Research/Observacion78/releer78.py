"""Multiple native MP4 checks, grouped by hand. First event inherited from old archive."""

import csv, json
import torch
import cv2 as cv
from referencia78 import EXAM
from inferir78 import HOME, HERE
from inferir77 import sha
from lector78 import Lector78


def verify_clips():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = Lector78()
    token = {"t90": 1.2}
    assert not reader.enabled and reader.medir(None, None, previo=token) is token
    inputs = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    checks = []
    for g in [EXAM]:
        for name in ["examen", "replica"]:
            subset = [r for r in inputs if r["group"] == g and r["name"] == name]
            source = {
                r["key"]: r
                for r in json.loads((HOME / "series" / f"{g}-{name}.json").read_text())
            }
            selected = [r for r in subset if r["78_seconds"] and not r["77C_seconds"]]
            for key in ("76_valid", "76_fp"):
                selected += [r for r in subset if r[key] == "True"][:2]
            selected += [
                r
                for r in subset
                if r["stage"] == "previo" and not r["T"] and not r["78_seconds"]
            ][:2]
            for kind in [True, False]:
                selected += [
                    r
                    for r in subset
                    if r["stage"] == "recuperado" and bool(r["T"]) == kind
                ][:3]
            for r in {a["key"]: a for a in selected}.values():
                path = HOME / g / name / "clips" / (r["key"] + ".mp4")
                meta = json.loads((path.parents[1] / (r["seed"] + ".json")).read_text())
                assert sha(path) == next(z["sha"] for z in meta if z["key"] == r["key"])
                row = reader.analizar(path, previo=source[r["key"]]["first"])
                err = {}
                for k, out in [
                    ("76", "previous76"),
                    ("77C", "previous77"),
                    ("78", "event"),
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
    (HERE / "Relectura.json").write_text(json.dumps(checks, indent=1))


if __name__ == "__main__":
    verify_clips()
