"""Mediciones por pares, casos discordantes, agregados y verificación de los entregables."""

from comparar287 import groups
from metricas287 import ROOT, report, read, compare
import numpy as np
import csv, json


def subset(pairs):
    pos, neg = zip(*pairs)
    present = [(u, v) for u, v in pairs if "scores" in u and "scores" in v]

    def order(i):
        if not present:
            return None
        diff = np.array([a["scores"][i] - b["scores"][i] for a, b in present])
        return float(np.mean((diff > 0) + 0.5 * (diff == 0)))

    def summary(k):
        return dict(
            positive=report(pos, k),
            negative=report(neg, k),
            together=sum(int(compare(a, k)[0] < 0.5 and not b[k]) for a, b in pairs),
        )

    return dict(
        n=len(pairs),
        profiles=len(present),
        order=[order(i) for i in [0, 1, 2, 4, 5]],
        byModel={
            k: summary(k)
            for k in ("244", "256", "262", "264", "268", "274", "280", "286")
        },
    )


def study(rows, name):
    index = {(r["bank"], r["seed"], r["slot"]): r for r in rows}
    pairs = []
    with (ROOT / "banco" / (name + ".csv")).open() as f:
        for r in csv.DictReader(f):
            a, b = [
                index[(r["group"], int(r["seed"]), int(r[key]))]
                for key in ("slot", "control")
            ]
            assert abs(a["T"] - float(r["t90"])) < 1e-6 and b["T"] is None
            pairs.append((a, b, r))

    def pick(func):
        pool = [(a, b) for a, b, r in pairs if func(a, b, r)]
        return subset(pool) if pool else None

    return dict(
        all=pick(lambda a, b, r: True),
        slow=pick(lambda a, b, r: 6 <= a["T"] < 8),
        glove=pick(lambda a, b, r: r["gloved"].lower() == "true"),
        bare=pick(lambda a, b, r: r["gloved"].lower() == "false"),
        at89=pick(lambda a, b, r: float(r["maxOnGrid"]) >= 0.89),
        limit89=pick(lambda a, b, r: float(r["limit"]) >= 0.89),
    )


def main():
    m, e, old, data = groups()
    r = read(ROOT / "Resultado.json")
    h = read(ROOT / "Relectura.json")
    assert (
        len({v["key"] for v in h}) == len(h) and max(v["difference"] for v in h) < 0.001
    )
    assert {v["key"] for v in m + e if bool(v["244"]) != bool(v["286"])}.issubset(
        v["key"] for v in h
    )
    change = []
    for label, rows in [("trial", m), ("confirm", e), *data.items()]:
        for v in rows:
            if any(
                bool(v[k]) != bool(v["244"])
                for k in ["256", "262", "264", "268", "274", "280", "286"]
            ):
                change.append(dict(bank=label, row=v))
    with (ROOT / "Tomas.csv").open() as f:
        lines = list(csv.reader(f))
        assert len(lines) == 2305 and all(len(z) == len(lines[0]) for z in lines)
    assert sum(len(g["286"]) for g in r["new"].values()) == sum(
        compare(v, "286")[1] and not compare(v, "244")[1] for v in m + e + old
    )
    out = dict(
        exam=study(m, "Gemelos287"),
        confirm=study(e, "GemelosConfirmacion"),
        changes=change,
    )
    assert out["exam"]["all"]["n"] == 672 and out["confirm"]["all"]["n"] == 192
    p = ROOT / "Auditoria.json"
    if not p.exists():
        p.write_text(
            json.dumps(out, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
        )
    assert read(p) == out
    print(
        "Pares verificados",
        864,
        "Cotejos MP4",
        len(h),
        "Cambios de admisión",
        len(change),
    )


if __name__ == "__main__":
    main()
