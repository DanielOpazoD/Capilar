"""Control de regresión con entradas históricas 514R no usadas para elegir la política."""

from hashlib import sha256
import json
import numpy as np
import torch
from rutas520 import HERE
from lector520 import interpret, verify
from metricas520 import measures, groups, criteria, type_error


def run():
    verify(True)
    torch.set_num_threads(1)
    file = HERE.parent / "Ciclos510/Entradas514R.npz"
    with np.load(file, allow_pickle=False) as z:
        rows = json.loads(z["meta"].item())
        feat = json.loads(z["features"].item())
        raw = z["x"]
    assert {r["seed"] for r in rows} == {
        31061000 + 1000 * i + j for i in range(3) for j in range(1, 9)
    }
    assert len(rows) == len({r["key"] for r in rows}) == 216
    for r, f, x in zip(rows, feat, raw, strict=True):
        a = json.loads(f)
        q = {} if "reject" in a else interpret(a, x)
        r.update({k: q.get(k) for k in ("496", "514R", "520", "reason520")})
        assert not r["496"] or r["496"] == r["520"]
    g = groups(rows)
    table = {
        k: {m: measures(g[k], m) for m in ("496", "514R", "520")}
        for k in ("total", "objetivo", "inferior", "control")
    }
    out = dict(
        sha256=sha256(file.read_bytes()).hexdigest(),
        groups=table,
        checks=criteria(table),
        changes=[
            dict(
                key=r["key"],
                out=r["520"],
                truth=r["T"],
                why=r["reason520"],
                error=type_error(r, "520"),
            )
            for r in rows
            if r["496"] != r["520"]
        ],
    )
    (HERE / "Replica520.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    print(out["checks"], len(out["changes"]))


if __name__ == "__main__":
    run()
