"""Cortes para la comparación. La anatomía y la curva simulada se puntúan por separado."""

import json
import sys
import time

import numpy as np

from campos552 import HERE, SETS, WORK
from matrices552 import full, prepared, read, times
from nivel552 import truncate


def timing(s, m):
    pre, post = times(s)
    # Duración disponible a partir de la retirada estimada. El tiempo real no se pasa al lector.
    return pre + post - np.array([r["onset"] for r in m])


def clip_base(x, raw, ends):
    # La entrada archivada del protocolo corto termina entre 1,7 y 2,2 s.
    # Los primeros 66 elementos son cuadros consecutivos (temporización relativa de 7 a 72).
    a = np.zeros((len(x), 144, 147), "f")
    d = np.zeros((len(x), 85, 169, 4), "f")
    v = (x[:, :66, 140] > 0) & (x[:, :66, 140] <= ends[:, None] + 1e-5)
    a[:, :66] = x[:, :66] * v[:, :, None]
    d[:, :66] = raw[:, :66] * v[:, :, None, None]
    return a, d


def prior(x, r, ab, m):
    from canales547 import maps
    from comparador550 import indicators
    from decision550 import decide, evidence
    from inferir543 import predict as base
    from inferir550 import predict
    from lector544 import cuts

    params = cuts()
    prev = np.array(
        [indicators(a, b, c, params) for a, b, c in zip(x, m, base(x), strict=True)]
    )
    z = maps(x, r, ab)
    e = evidence(z, predict(z), prev, m)
    cut = json.loads((HERE.parent / "Ciclos546/Ajuste550.json").read_text())["cut"]
    return np.column_stack(
        [prev, decide(e, cut), e["estimate"], e["score"], e["confidence"]]
    )


def prepare_prior(group):
    import torch
    from evaluar550 import seal
    from sellar544 import verify

    verify()
    assert seal() == json.loads((HERE.parent / "Ciclos546/Sello550.json").read_text())
    torch.set_num_threads(2)
    sets = SETS[group]
    for k in range(0, len(sets), 8):
        part = sets[k : k + 8]
        if all((WORK / "base" / f"{s}.npy").exists() for s in part):
            continue
        block = []
        for s in part:
            x, raw, _, _ = read(s)
            _, ab, m = prepared(s)
            a, d = clip_base(x, raw, timing(s, m))
            block.append((a, d, ab, m))
        xs, rs, abs_, ms = zip(*block)
        res = prior(
            np.concatenate(xs), np.concatenate(rs), np.concatenate(abs_), sum(ms, [])
        )
        for s, q in zip(part, np.split(res, len(block)), strict=True):
            np.save(WORK / "base" / f"{s}.npy", q)
        print(group, k + len(part), flush=True)


def dataset(group, long=False):
    seeds = [s for s in SETS[group] if not long or full(s)]
    sample = [prepared(s) for s in seeds]
    z, ab, m = zip(*sample)
    dt = np.concatenate([timing(s, r) for s, r in zip(seeds, m)])
    z = np.concatenate(z)
    base = np.concatenate([np.load(WORK / "base" / f"{s}.npy") for s in seeds])
    return dict(
        hands=np.repeat(seeds, 9),
        z=z,
        ab=np.concatenate(ab),
        m=sum(m, []),
        ends=dt,
        base=base,
    )


def clip(d, mode):
    if mode == "corto":
        ends = d["ends"]
    else:
        ends = d["ends"] + float(mode) - np.array([times(s)[1] for s in d["hands"]])
    # Nunca usar imágenes posteriores a 8 s del reloj del lector.
    return truncate(d["z"], np.minimum(8.0, ends))


if __name__ == "__main__":
    (WORK / "base").mkdir(exist_ok=True, parents=True)
    for name in sys.argv[1:]:
        for _ in range(900):
            if all((WORK / "mapas" / f"{s}.npz").is_file() for s in SETS[name]):
                break
            time.sleep(4)
        prepare_prior(name)
