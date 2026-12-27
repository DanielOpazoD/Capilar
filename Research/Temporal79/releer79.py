"""Multiple native MP4 checks, grouped by hand. First event inherited from old archive."""

import csv, json
import torch
import cv2 as cv
from datos79 import EXAM, HERE
from inferir78 import HOME
from inferir77 import sha
from lector79 import Lector79


def verify_clips(group=EXAM, src="Comparacion.csv", dest="Relectura.json"):
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    reader = Lector79()
    token = {"t90": 1.2}
    assert not reader.enabled and reader.medir(None, None, previo=token) is token
    inputs = list(csv.DictReader((HERE / src).open()))
    checks = []
    for g in [group]:
        for name in ["examen", "replica"]:
            subset = [r for r in inputs if r["group"] == g and r["name"] == name]
            source = {
                r["key"]: r
                for r in json.loads((HOME / "series" / f"{g}-{name}.json").read_text())
            }
            selected = [r for r in subset if r["79_seconds"] and not r["77C_seconds"]]
            for key in ("77C_valid", "77C_fp"):
                selected += [r for r in subset if r[key] == "True"][:2]
            selected += [
                r
                for r in subset
                if r["signal"] == "True" and not r["T"] and not r["79_seconds"]
            ][:2]
            for kind in [True, False]:
                selected += [
                    r
                    for r in subset
                    if r["reason"] == "control óptico" and bool(r["T"]) == kind
                ][:3]
            for r in {a["key"]: a for a in selected}.values():
                path = HOME / g / name / "clips" / (r["key"] + ".mp4")
                meta = json.loads((path.parents[1] / (r["seed"] + ".json")).read_text())
                assert sha(path) == next(z["sha"] for z in meta if z["key"] == r["key"])
                row = reader.analizar(path, previo=source[r["key"]]["first"])
                err = {}
                for k, out in [
                    ("77C", "previous77"),
                    ("79", "event"),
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
    (HERE / dest).write_text(json.dumps(checks, indent=1))


if __name__ == "__main__":
    verify_clips()
