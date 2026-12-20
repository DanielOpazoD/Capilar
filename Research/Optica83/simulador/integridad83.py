"""Comprobar los MP4 nuevos contra el diseño y el historial de 82. No usa lectores."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import integridad82 as audit
import numpy as np

from peliculas83 import ROOT, SETS, base, configure

REPORT = Path(__file__).with_name("Integridad.json")


def main():
    if not __debug__:
        raise ValueError("No usar -O")
    configure()
    audit.ROOT = ROOT
    old = []
    for name in ("ajuste", "prueba", "testigo", "desafio"):
        old.extend(audit.record(ROOT.parent / "r82" / f"{name}.json"))
    assert len(old) == 2244
    out = dict(previousVideos=len(old), groups={})
    allrows = []
    for group, seeds in SETS.items():
        rows = []
        rgb = []
        for seed in seeds:
            clips, diff = audit.check(group, seed)
            rows.extend(clips)
            rgb.append(diff)
        file = ROOT / f"{group}.json"
        assert len(rows) == 480 and rows == audit.record(file)
        allrows.extend(rows)
        hosts = rows[::10]
        rec = dict(
            hands=len(hosts),
            videos=len(rows),
            gloves=sum(r["glove"] for r in hosts),
            camera=Counter(r["camera81"] for r in hosts),
            augmented=sum(r["tissue81"] > 1 for r in hosts),
            manifest=sha256(file.read_bytes()).hexdigest(),
        )
        assert rec["camera"] == {"examen": 24, "replica": 24}
        assert rec["augmented"] == (48 if group == "prueba" else 0)
        bands = Counter(
            (r["camera81"], 4 if r["T"] < 6 else 6 if r["T"] < 8 else 8)
            for r in rows[2::10]
        )
        assert len(bands) == 6 and set(bands.values()) == {8}
        rec["longPerBandPerCamera"] = 8
        for j in base.PARENT:
            clips = rows[j::10]
            rec[j] = dict(
                n=len(clips),
                early=sum(
                    r["firstDifference82"] < r["protectedFrames82"] for r in clips
                ),
                invisible=sum(
                    r["firstDifference82"] >= round(r["start"] * 30) + 301
                    for r in clips
                ),
            )
            if j >= 8:
                x = np.array(rgb)[:, j - 8]
                rec[j].update(
                    medianRGB=np.median(x, 0).tolist(),
                    direction=int((x[:, 1] * (1 if j == 8 else -1) > 0).sum()),
                )
        out["groups"][group] = rec
        print(group, len(rows), flush=True)
    assert len({r["seed"] for r in allrows}) == 96
    for k in ("seed", "key", "sha"):
        assert {r[k] for r in old}.isdisjoint(r[k] for r in allrows)
    for k in ("key", "sha"):
        assert len({r[k] for r in allrows}) == 960
    REPORT.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
