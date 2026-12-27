"""Comparación pareada con la regla 244 y los otros dos lectores congelados."""

from metricas251 import ROOT, KEYS, read, report, compare, matched, resample, strata
import numpy as np
from collections import Counter
import csv, json


def groups():
    data = {p.stem: read(p) for p in sorted((ROOT / "lecturas").glob("*.json"))}
    main = sum([data.pop("X" + k) for k in ("173", "deriva", "estres")], [])
    old = sum(data.values(), [])
    assert len(main) == 1920 and len({r["seed"] for r in main}) == 240
    assert len({r["key"] for r in main}) == 1920 and len(old) == 17856
    for k in ("key", "seed"):
        assert {r[k] for r in main}.isdisjoint(r[k] for r in old)
    for r in main + old:
        if r["244"]:
            assert r["250"]
        for k in KEYS:
            if r[k]:
                assert abs(r[k]["at"] - r[k]["onset"] - 9.9) < 0.0001
    return main, data, old


def coherence(rows):
    r = [a for a in rows if "p" in a]
    prev = np.array([a["p244"] for a in r])
    new = np.array([a["p"] for a in r])
    assert np.isfinite(new).all() and (new >= 0).all() and (new <= 1).all()
    assert (new[:, 0] >= new[:, 1]).all() and (new[:, 0] + new[:, 2] <= 1.0000001).all()
    target = np.array([[a["T"] is not None, a["terminal"]] for a in r])

    def metrics(p):
        return dict(
            inversions=int((p[:, 1] > p[:, 0] + 1e-6).sum()),
            brier=((p[:, :2] - target) ** 2).mean(0).tolist(),
            mean=p[:, :2].mean(0).tolist(),
        )

    return {
        "profiles": len(r),
        "truth": target.mean(0).tolist(),
        "244": metrics(prev),
        "250": metrics(new),
    }


def slowclock(rows, k):
    a = [r for r in rows if r[k] and 6 <= (r["T"] or 0) < 8 and not compare(r, k)[1]]
    if len(a) < 2:
        return None
    times = np.array([r["T"] for r in a])
    pred = np.array([r[k]["t90"] for r in a])
    return dict(
        slope=float(np.polyfit(times, pred, 1)[0]),
        bias=float((pred - times).mean()),
        quantile95=float(np.quantile(abs(pred - times), 0.95)),
        constantHits=int((abs(times - 7) < 0.5).sum()),
    )


def analyze():
    main, archive, old = groups()
    sets = strata(main)
    slow = sets["t2"]
    blocks = {**sets, "old": old, "all": old + main}
    for j in range(8):
        blocks["band" + str(j)] = [
            r for r in slow if 6 + 0.25 * j <= r["T"] < 6.25 + 0.25 * j
        ]
    perf = {k: {model: report(v, model) for model in KEYS} for k, v in blocks.items()}
    assert len(slow) == 480 and perf["total"]["250"]["positive"] == 864
    assert perf["old"]["244"]["valid"] == 1879 and perf["old"]["244"]["fp"] == 3
    new = {
        b: {
            k: [r["key"] for r in v if compare(r, "250")[1] and not compare(r, k)[1]]
            for k in KEYS[:-1]
        }
        for b, v in [("trial", main), *archive.items()]
    }
    diff = {
        k: {b: matched(blocks[b], k) for b in ("t2", "total", "old", "base", "alto")}
        for k in KEYS[:-1]
    }
    t, u = perf["t2"]["244"], perf["t2"]["250"]
    a, b = perf["total"]["244"], perf["total"]["250"]
    tests = dict(
        more=u["valid"] > t["valid"],
        hits=u["hit"] > t["hit"],
        precision=u["precision"] >= t["precision"],
        mae=u["mae"] <= t["mae"],
        zero=b["fp"] == 0,
        new=not any(v["244"] for v in new.values()),
        large=b["large"] <= a["large"],
        total=b["hit"] >= a["hit"],
        fast=perf["t0"]["250"]["hit"] >= perf["t0"]["244"]["hit"],
    )
    return dict(
        sets=perf,
        criteria=tests,
        passed=all(tests.values()),
        paired=diff,
        new=new,
        calibration=coherence(main),
        bootstrap={k: resample(blocks[k], "244") for k in ["total", "t2"]},
        clocks={k: slowclock(main, k) for k in KEYS},
        missing=dict(Counter(r["via"] for r in slow if not r["250"])),
    )


def output():
    a = analyze()
    path = ROOT / "Resultado.json"
    if not path.exists():
        path.write_text(
            json.dumps(a, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(path) == a
    main, _, _ = groups()
    with (ROOT / "Tomas.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "clave",
                "mano_simulada",
                "grupo",
                "contraste",
                "T90_real_s",
                *KEYS,
                "FP_250",
                "error_250_s",
                "admisión",
                "P_cruce",
                "P_meseta",
                "P_detención",
                "P_acierto_condicional_previo",
                "margen_RG",
                "fracción_cuadrantes",
            ]
        )
        for r in main:
            e, fp = compare(r, "250")
            w.writerow(
                [
                    r["key"],
                    r["seed"],
                    r["bank"],
                    r["contrast"],
                    r["T"],
                    *[round(r[k]["t90"], 6) if r[k] else None for k in KEYS],
                    int(fp),
                    round(e, 6) if np.isfinite(e) else None,
                    r["via"],
                    *r.get("p", [None] * 4),
                    r.get("margen"),
                    r.get("cuadrantes"),
                ]
            )
    for k in ["total", "t2", "base", "alto", "old"]:
        print(
            k,
            [
                (m, v["valid"], v["hit"], round(v["mae"] or 0, 5), v["fp"])
                for m, v in a["sets"][k].items()
            ],
        )
    print(a["criteria"])


if __name__ == "__main__":
    output()
