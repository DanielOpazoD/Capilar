"""Análisis posterior del mecanismo, condicionado a seguimiento en los cuatro archivos."""

from concurrent.futures import ProcessPoolExecutor
from parejas150 import (
    labels,
    read_rows,
    samples,
    fixed,
    target,
    read,
    write,
    folder,
    torch,
    np,
)
from lector142 import optical
from lector148 import screen
from bancos150 import policy148, ROOT, CACHE
from inferir152 import infer
from confirmar153 import uncertain, decide


def review(k):
    torch.set_num_threads(1)
    allkeys = [key for s in read(target / "Codec.json") for key in s["keys"]]
    rows = {l: read_rows(l, allkeys) for l in labels}
    keep = [
        i
        for i in range(len(allkeys))
        if all(rows[l][i]["idx"] is not None for l in labels)
    ]
    keys = [allkeys[i] for i in keep]
    pos = np.array([rows[k][i]["T"] is not None for i in keep])

    def sample(l):
        path = CACHE / "cache/estres155" if l == "crf27" else folder / "cache" / l
        idx = [rows[l][i]["idx"] for i in keep]
        with np.load(path / "detector.npz") as v:
            return {q: v[q][idx] for q in v.files}

    rgb = sample("rgb0")
    own = sample(k)
    policy = read(ROOT / "r153/Politica.json")["gate"]

    def optical_gate(raw, original):
        x = optical(raw)
        x[:, :, :172] = 0
        a, m, f, _ = screen(x, policy148())
        n = infer(x, False, False)
        risk, conflict = uncertain(x, f["persistent"])

        def select(prior):
            return decide(n, m, f, risk, prior, policy, conflict)[0]

        if original:
            np.testing.assert_array_equal(a, own["base"])
            np.testing.assert_array_equal(select(own["previous"]), own["sel"])
        return select(rgb["previous"])

    def report(v):
        return dict(
            valid=int((pos & v).sum()),
            fp=[t for t in np.array(keys)[v & ~pos].tolist()],
            added=int((pos & v & ~rgb["sel"]).sum()),
            lost=int((pos & ~v & rgb["sel"]).sum()),
        )

    out = dict(
        positive=int(pos.sum()),
        controls=int((~pos).sum()),
        rgb=report(rgb["sel"]),
        fixed=report(optical_gate(fixed(keys, k), False)),
        free=report(optical_gate(samples(keys, k), True)),
        observed=report(own["sel"]),
    )
    print(k, out, flush=True)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        out = dict(zip(labels[:-1], pool.map(review, labels[:-1]), strict=True))
    write(target / "Ruta.json", out)
