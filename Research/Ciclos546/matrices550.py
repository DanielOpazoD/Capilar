"""Exporta solo entradas de cámara sintéticas y supervisión de desarrollo, por mano."""

import sys, json
from hashlib import sha256
import numpy as np
from contacto546 import HERE, Z, GROUPS, load, estimate, data, folder
from canales547 import maps, STEPS
from grupos544 import root, WORK as PRIOR


def labels(s, x, m):
    assert s in GROUPS["entrena"] or s in GROUPS["verifica"]
    truth = json.loads((root(s) / f"meta/{s}.json").read_text())
    with np.load(PRIOR / f"data/{s}.npz") as f:
        audit = f["audit"][:, STEPS]
        old = json.loads(str(f["meta"]))
    rows = []
    for i, (r, b, a) in enumerate(zip(truth, m, audit, strict=True)):
        assert r["key"] == b["key"] == old[i]["key"]
        assert b["onset"] == old[i]["onset"] and np.allclose(
            b["center"], old[i]["center"]
        )
        u = x[i, STEPS, 140] + b["onset"] - b["pre"]
        y = np.interp(u, np.arange(301) / 30, r["recovery"] or [0.0] * 301)
        visible = u + 1e-5 >= (r["T"] or 100)
        same = (a[:, 0] > 0) & (a[:, 1] >= 0.80) & (a[:, 3] <= 1)
        rows.append(np.r_[float(r["case"] != "nula"), r["T"] or 0.0, y, visible, same])
    return np.asarray(rows, "f")


def encode(group, models):
    blocks = []
    for i, s in enumerate(GROUPS[group]):
        x, raw, d, m = data(s)
        assert all(r["seed"] == s for r in m)
        assert [(r["case"], r["crf"]) for r in m] == [
            (a, c) for a in ("llega", "detenida", "nula") for c in (0, 18, 28)
        ]
        pr = estimate(models, x, raw, d)
        z = maps(x, raw, pr)
        block = dict(x=z)
        if group in ["entrena", "verifica"]:
            block.update(label=labels(s, x, m))
        else:
            # Guardar máscaras para auditar, nunca se cargan a la nube.
            block.update(local=pr)
        blocks.append(block)
        if i % 24 == 0:
            print(group, i, flush=True)
    return {k: np.concatenate([b[k] for b in blocks]) for k in blocks[0]}


def run():
    models = load()
    for name in sys.argv[1:]:
        if name == "desarrollo":
            groups = ["entrena", "verifica"]
            matrices = {
                k + "_" + n: v for k in groups for n, v in encode(k, models).items()
            }
            p = Z / "nube/banco550.npz"
            p.parent.mkdir(exist_ok=True)
            np.savez_compressed(p, **matrices)
            card = dict(
                seeds={k: GROUPS[k] for k in groups},
                n=len(matrices["entrena_x"]),
                v=len(matrices["verifica_x"]),
                input=sha256(p.read_bytes()).hexdigest(),
                hashes={
                    k: sha256(v.tobytes()).hexdigest() for k, v in matrices.items()
                },
            )
            (HERE / "nube/matrices.json").write_text(json.dumps(card, indent=2) + "\n")
            print("nube", card["n"], card["v"], flush=True)
        else:
            if name != "ajuste":
                assert (folder(GROUPS[name][0]) / "test.npz").is_file()
            np.savez(Z / (name + ".npz"), **encode(name, models))


if __name__ == "__main__":
    run()
