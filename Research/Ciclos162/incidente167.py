"""Contrastar desde los MP4 el momento estimado con la primera diferencia visible."""

import hashlib
import json
from verificar167 import read, OUT, ROOT, score


def analyze():
    import cv2
    import numpy as np

    data = read("LecturasEstres.json")
    false = [r for r in data if score(r, r["event"])["fp"]]
    report = []
    for control in false:
        positive = next(
            r
            for r in data
            if r["seed"] == control["seed"] and r["slot"] == control["slot"] - 1
        )
        root = ROOT.parents[1] / "build/ciclos162/estres/reto"
        manifest = json.loads((root / f"{control['seed']}.json").read_text())
        clips = []
        for r in (positive, control):
            m = manifest[r["slot"]]
            assert m["fps"] == 30 and m["key"] == r["key"]
            path = root / "clips" / (r["key"] + ".mp4")
            assert hashlib.sha256(path.read_bytes()).hexdigest() == m["sha"]
            clips.append(cv2.VideoCapture(str(path)))
        different = []
        n = 0
        while True:
            a, x = clips[0].read()
            b, y = clips[1].read()
            assert a == b
            if not a:
                break
            if not np.array_equal(x, y):
                different.append(n)
            n += 1
        for capture in clips:
            capture.release()
        assert positive["start"] == control["start"]
        report.append(
            dict(
                seed=control["seed"],
                keys=[positive["key"], control["key"]],
                count=n,
                firstDifferent=different[0],
                start=control["start"],
                differenceSeconds=different[0] / 30 - control["start"],
                reference=positive["T"],
                estimatedPositive=positive["event"]["t90"],
                estimatedControl=control["event"]["t90"],
                announcedAt=control["event"]["at"] - control["start"],
            )
        )
    (OUT / "Incidente.json").write_text(json.dumps(report, indent=1) + "\n")
    print(report)


if __name__ == "__main__":
    analyze()
