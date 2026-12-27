"""Factorial pareado de la entrada y de la calibración. Sin ampliar la muestra."""

import json
from random import Random
from verificar173 import ROOT, read, score, stats

TARGET = ROOT / "r168"


def load(k):
    return json.loads((TARGET / k).read_text())


def measure(rr, ss):
    a = [score(r, r[k]) for r, k in rr]
    b = [score(r, r[k]) for r, k in ss]
    assert [(r["key"], r["T"]) for r, _ in rr] == [(r["key"], r["T"]) for r, _ in ss]

    def change(k):
        v = [int(y[k]) - int(x[k]) for x, y in zip(a, b)]
        # Dos videos por mano, en el mismo orden.
        d = [i + j for i, j in zip(v[::2], v[1::2])]
        assert len(d) == 96
        rng = Random(168173)
        s = sorted(100 * sum(rng.choices(d, k=96)) / 96 for _ in range(10000))
        return dict(
            delta=sum(d), gained=v.count(1), lost=v.count(-1), points=[s[250], s[9749]]
        )

    return {k: change(k) for k in ("hit", "valid", "fp")}


def compare():
    keys = [k for pair in load("Codec.json") for k in pair["keys"]]
    assert len(keys) == len(set(keys)) == 192

    def order(rows):
        index = {r["key"]: r for r in rows}
        return [index[k] for k in keys]

    mov = order(read("LecturasEstres.json"))
    rgb = order(load("Lecturasrgb0.json"))
    assert len(set(r["seed"] for r in rgb)) == 96
    for j, (r, s) in enumerate(zip(mov, rgb, strict=True)):
        assert all(
            r[k] == s[k] for k in ("seed", "slot", "camera", "glove", "start", "T")
        )
        assert (r["T"] is None) == bool(j % 2)
        if j % 2:
            assert r["seed"] == mov[j - 1]["seed"]
    data = {
        "movMov": (mov, "event"),
        "movRGB": (mov, "swapped"),
        "rgbMov": (rgb, "swapped"),
        "rgbRGB": (rgb, "event"),
    }
    out = {label: stats(rows, k) for label, (rows, k) in data.items()}

    def pairs(label):
        rows, k = data[label]
        return [(r, k) for r in rows]

    results = dict(
        all=out,
        prior166={k: stats(rr, "prior166") for k, rr in [("mov", mov), ("rgb", rgb)]},
        common=sum(
            r["idx"] is not None and s["idx"] is not None for r, s in zip(mov, rgb)
        ),
        contrasts={
            a + "-" + b: measure(pairs(a), pairs(b))
            for a, b in [
                ("movMov", "rgbRGB"),
                ("movMov", "rgbMov"),
                ("movRGB", "rgbRGB"),
                ("movMov", "movRGB"),
                ("rgbMov", "rgbRGB"),
            ]
        },
    )
    (TARGET / "Pares.json").write_text(
        json.dumps(results, allow_nan=False, indent=1) + "\n"
    )
    return results


if __name__ == "__main__":
    print(compare()["all"])
