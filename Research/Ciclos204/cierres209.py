"""Comparador por ventanas cerradas. No interviene en el lector 208."""

from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent


def calculate():
    from rutas204 import U
    from lector202 import prefixes
    from sello202 import verify
    import torch

    verify()
    torch.set_num_threads(1)
    with np.load(U / "registro/transfer.npz") as f:
        keys = f["keys"].tolist()
        raw, start = f["raw"], f["start"]
    rows = prefixes(raw, start)
    hz = np.stack([r["hzPrefix"] for r in rows])
    # El vector del atlas contiene reposo en la posición cero.
    for end in (2, 10, 20, 30, 37):
        alt = raw.copy()
        alt[:, end + 1 :] = 255
        other = np.stack([r["hzPrefix"] for r in prefixes(alt, start)])
        np.testing.assert_array_equal(hz[:, :end], other[:, :end])
    return {
        k: dict(event=r["prefijo"], start=float(t), p=r["hzPrefix"])
        for k, r, t in zip(keys, rows, start, strict=True)
    }


def describe(out):
    from comparar209 import summary

    hands = json.loads((ROOT / "frontera/Escenas.json").read_text())
    items = []
    ranks = []
    for hand in hands:
        profiles = []
        for j, clip in enumerate(hand["clips"]):
            rec = out.get(clip["key"])
            if j and rec and (baseline := out.get(hand["clips"][0]["key"])):
                assert baseline["start"] == rec["start"]
                ends = rec["start"] + 0.625 + np.arange(38) * 0.25
                same = ends < hand["first"]["0" + str(j)] / 30
                np.testing.assert_array_equal(
                    np.array(rec["p"][:38])[same], np.array(baseline["p"][:38])[same]
                )
            items.append(
                dict(
                    T=None if j else hand["T"],
                    start=hand["k0"] / 30,
                    key=clip["key"],
                    ref=rec["event"] if rec else None,
                )
            )
            if rec:
                ends = rec["start"] + 0.625 + np.arange(38) * 0.25
                t = hand["T"] + hand["k0"] / 30
                cuts = ends[:, None] <= t + np.array(
                    [0, 0.125, 0.25, 0.5, 1, 2, np.inf]
                )
                profiles.append(np.array(rec["p"][:38]) @ cuts)
        if len(profiles) == 4:
            a = np.stack(profiles)
            ranks.append(a[0] - a[1:].max(0))
    assert len(items) == 256
    delta = np.stack(ranks)
    return dict(
        profiles=len(out),
        complete=len(delta),
        higher=(delta > 1e-6).sum(0).tolist(),
        lower=(delta < -1e-6).sum(0).tolist(),
        score=summary(items, "ref"),
    )


if __name__ == "__main__":
    import sys

    path = ROOT / "Cierres.json"
    if "--procesar" in sys.argv:
        out = calculate()
        path.write_text(
            json.dumps(dict(rows=out, report=describe(out)), indent=1, allow_nan=False)
            + "\n"
        )
    d = json.loads(path.read_text())
    assert describe(d["rows"]) == d["report"]
    print(d["report"])
