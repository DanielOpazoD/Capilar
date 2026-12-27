"""Desafío óptico secundario, separado del examen principal."""

import torch
from auditoria.pares import score
from datos82 import raw, from_video
from evaluar82 import save, reader_batch, table
from inferir82 import load
from sellar82 import verify


def stats(rows):
    out = {}
    for name, label in [("81", "base"), ("82", "event")]:
        pairs = []
        for i in range(24):
            h = rows[6 * i : 6 * i + 6]
            assert len(h) == 6 and len({r["seed"] for r in h}) == 1
            assert [r["slot"] for r in h] == list(range(6))
            assert h[0]["T"] == h[2]["T"] == h[4]["T"] and 4 <= h[0]["T"] <= 9.5
            assert not any(r["T"] for r in h[1::2])
            pairs.append([score(r, r[label]) for r in h])
        group = {}
        for j, arm in enumerate(["limpio", "brillo", "optico"]):
            good = [p[2 * j] for p in pairs]
            controls = [p[2 * j + 1] for p in pairs]
            group[arm] = dict(
                n=24,
                valid=sum(a["valid"] for a in good),
                hits=sum(a["hit"] for a in good),
                early=sum(a["early"] for a in good),
                false=sum(a["fp"] for a in controls),
            )
        group["allThree"] = sum(all(r["hit"] for r in p[::2]) for p in pairs)
        out[name] = group
    out["newFPs"] = [
        r["key"]
        for r in rows
        if score(r, r["event"])["fp"] and not score(r, r["base"])["fp"]
    ]
    return out


if __name__ == "__main__":
    torch.set_num_threads(2)
    verify()
    rr, full = raw({"desafio": range(3700001, 3700025)})
    assert len(rr) == 144
    reader_batch(rr, *from_video(rr, full), load())
    table(rr, "Desafio.csv")
    save("Reto.json", rr)
    save("Desafio.json", stats(rr))
    print(stats(rr))
