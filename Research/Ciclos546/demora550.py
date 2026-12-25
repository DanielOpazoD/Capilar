"""Falsación descriptiva bajo compresión fuerte. No se toman decisiones de T90 con el gemelo."""

from contacto546 import HERE, Z
from sensor534 import read
import numpy as np
import json


def sequence(s):
    root = Z / "ondas"
    meta = json.loads((root / f"banco/meta/{s}.json").read_text())
    r = meta[2]
    pre = round(r["start"] * 30)
    hit = round(r["T"] * 30)
    with np.load(root / f"data/{s}.npz") as f:
        end = round(json.loads(str(f["meta"]))[2]["post"] * 30)
    with np.load(root / f"masks/{s}.npz") as f:
        mask, step = f["masks"], f["steps"]
    assert end >= hit and r["crf"] == meta[5]["crf"] == 28
    u, v = [
        read(root / f"banco/clips/{meta[j]['key']}.mp4", pre, pre + end)[0]
        for j in (2, 5)
    ]
    d = np.array(
        [
            abs(a.astype("f") - b)[mask[np.argmin(abs(step - i))] == 0].mean()
            for i, (a, b) in enumerate(zip(u, v))
        ]
    )
    assert len(d) == end + 1

    def first(m):
        ix = np.flatnonzero(m)
        return int(ix[0] - hit) if len(ix) else None

    return dict(
        hand=s,
        hit=hit,
        last=end,
        same=bool(d[hit] == 0),
        equalThrough=bool((d[: hit + 1] == 0).all()),
        firstDifferent=first(d > 0),
        firstThree=first((d[:-2] > 0) & (d[1:-1] > 0) & (d[2:] > 0)),
        series=d.round(5).tolist(),
    )


def run():
    data = json.loads((HERE / "Contraste550.json").read_text())
    hands = [
        r["hand"] for r in data["rows"] if r["phase"] == "cruce" and r["crf"] == 28
    ]
    rows = [sequence(s) for s in hands]
    assert sum(r["same"] for r in rows) == data["aggregate"]["cruce28"]["identical"]
    group = [r for r in rows if r["equalThrough"]]
    frames = [r["firstDifferent"] for r in group]
    out = dict(
        total=len(rows),
        equalThrough=len(group),
        frames=frames,
        until=[
            dict(
                seconds=k / 30,
                observed=sum(r["last"] - r["hit"] >= k for r in group),
                different=sum(
                    r["firstDifferent"] <= k for r in group if r["last"] - r["hit"] >= k
                ),
            )
            for k in [3, 6, 9, 15]
        ],
        rows=rows,
    )
    print({k: v for k, v in out.items() if k != "rows"})
    (HERE / "Demora550.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()
