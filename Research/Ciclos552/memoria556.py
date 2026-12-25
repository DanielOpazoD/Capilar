"""Un instante fijo antes del final de la película. No se recorren umbrales temporales."""

import json
import time
from unittest.mock import patch

import numpy as np

import campos552 as c
from archivo556 import clip_base, prior
from decision556 import decide
from dinamica554 import indicators
from historico556 import SEEDS, archive, full
from inferir556 import predict
from matrices552 import prepared, read, times
from nivel552 import truncate
from politica556 import digest, verify
from verdad556 import truth


def keep(early, late):
    return late["ok"] & (late["progress"] >= early["progress"] - 0.05)


def forecast(block):
    data = []
    for s in block:
        x, raw, _, _ = read(s)
        z, ab, m = prepared(s)
        short, b = clip_base(x, raw, np.full(9, 2.0))
        data.append((short, b, z, ab, m))
    stack = list(zip(*data))
    x, r, z, a = [np.concatenate(seq) for seq in stack[:4]]
    m = sum(stack[4], [])
    base = prior(x, r, a, m)
    votes = []
    for cut in [2.0, 4.0]:
        q = truncate(z, np.full(len(m), cut))
        votes.append(indicators(q, a, m, predict(q)))
    v, w = votes
    p = decide(v, base, "corto")["pred"]
    standalone = decide(w, base, "4")["pred"]
    persistent = np.where(keep(v, w), p, np.nan)
    return np.column_stack(
        [base[:, 0], base[:, 12], p, persistent, standalone, v["end"], w["end"]]
    )


def register():
    verify()
    folder = c.WORK / "memoria"
    folder.mkdir(exist_ok=True)
    files = []
    for i in range(0, len(SEEDS), 8):
        path = folder / f"b{i}.npy"
        block = SEEDS[i : i + 8]
        for _ in range(240):
            if all((c.WORK / f"mapas/{s}.npz").is_file() for s in block):
                break
            time.sleep(5)
        if not path.exists():
            np.save(path, forecast(block))
        files.append(path)
        print("Lecturas", i + 8, flush=True)
    hashes = {p.name: digest(p) for p in files}
    (folder / "firma.json").write_text(json.dumps(hashes))
    return np.concatenate([np.load(p) for p in files])


def audit(a):
    z, ab, rows = zip(*(prepared(s) for s in SEEDS))
    hands = np.repeat(SEEDS, 9)
    m = sum(rows, [])
    d = dict(hands=hands, m=m, ab=np.concatenate(ab))
    # La máscara cubre 0,30–5 s. Se exige identidad durante el seguimiento completo.
    b = truth(d, "4")
    gap = np.array([r["onset"] - times(s)[0] for r, s in zip(m, hands)])
    assert np.max(gap) <= 1
    np.savez_compressed(
        c.HERE / "Memoria556.npz",
        seed=hands,
        p=a,
        delta=gap,
        y=b["y"],
        control=b["control"],
        core=b["core"],
        anatomy=b["anatomy"],
    )


if __name__ == "__main__":
    from verificacion550 import validate

    validate()
    with (
        patch.object(c, "folder", archive),
        patch("matrices552.full", full),
        patch("verdad556.full", full),
    ):
        audit(register())
