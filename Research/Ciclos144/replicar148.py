"""Réplica adicional. Usar el lector cerrado más una sola vía de rescate."""

import sys, hashlib, json
import numpy as np
import torch
import bancos144 as b
import campo144
from invariante148 import review, supplement
from lector148 import screen, finish
from lector142 import finish as prior_finish
from inferir140 import infer as infer140
from inferir146 import infer
from inferir134 import infer as infer134, load as nets134
from verificar149 import stats, score
from sello148 import check

dest = b.ROOT / "r148r"


def digest():
    return {
        name: hashlib.sha256((b.ROOT / name).read_bytes()).hexdigest()
        for name in [
            "r148r/Hipotesis.md",
            "invariante148.py",
            "replicar148.py",
            "r149/Sello.json",
        ]
    }


def main():
    check()
    if "--sellar" in sys.argv:
        with (dest / "Sello.json").open("x") as f:
            json.dump(digest(), f, indent=2)
        return
    assert b.read(dest / "Sello.json") == digest()
    assert not (dest / "Lecturas.json").exists()
    torch.set_num_threads(2)
    b.CACHE = campo144.CACHE = b.CACHE / "replica"
    policy = b.read(b.ROOT / "r147/Politica.json")
    rr, x, *_ = campo144.profiles("estres")
    x = x.copy()
    x[:, :, :172] = 0
    a, m, f, o = screen(x, policy)
    g = review(x)
    assert len(rr) == 768
    rows, u, sat = b.films("estres149")
    assert [r["key"] for r in rows] == [r["key"] for r in rr]
    assert np.array_equal(u.x[:, :, 172:], x[:, :, 172:])
    old, prior, last = b.summarize(b.legacy(u, sat), infer134(nets134(), u.x), u.x)
    decision, risk = supplement(a, f, m, old["previous"], g)
    h, z = infer140(x, True, False), infer(x, True, False)
    ref, _ = prior_finish(f["earlier"], u.start, old, h, b.policy142())
    e, _ = finish(decision, u.start, old, h, z, o, policy["clock"])
    for r in rows:
        i = r["idx"]
        r["base"] = r["anchor"]
        r["prev"] = prior[i] if i is not None else r["origin"]
        r["last"] = last[i] if i is not None else r["origin"]
        r["reference"] = ref[i] if i is not None else None
        r["event"] = e[i] if i is not None and a[i] else None
        r["extra"] = e[i] if i is not None else None
        r["risk"] = float(risk[i]) if i is not None else None
        r["persistent"] = bool(f["persistent"][i]) if i is not None else False
        if r["extra"] and not r["event"]:
            assert r["persistent"] and r["last"] and r["risk"] < 0.031
    b.write(dest / "Lecturas.json", rows)
    for k in ["origin", "base", "prev", "last", "reference", "event", "extra"]:
        print(k, stats(rows, k), flush=True)


if __name__ == "__main__":
    main()
