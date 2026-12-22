"""Auditoría secundaria del reloj fijo y análisis del control nuevo. Sin ajuste."""

from comparar251 import groups
from metricas251 import report, read, ROOT, compare
import numpy as np
import json, sys


def pair():
    from rutas246 import T, BUILD
    from lector250 import analyze
    from lectorConservador import restrict

    bank = BUILD / "ciclos210/banco/173"
    folder = T / "entradas"
    src = read(folder / "215.json")
    raw = read(bank / "testigo.json")
    ref = np.load(bank / "referencia.npz")
    curves = []
    for item in raw:
        if item["seed"] != 11300102 or item["index82"] not in (2, 3):
            continue
        k = item["key"]
        meta = next(s for s in src if s["key"] == k)
        p = bank / "testigo/clips" / (k + ".mp4")
        actual = analyze(p)
        safe = restrict(actual)
        d = ref["d"][list(ref["keys"]).index(k)]
        q = np.load(T / "contraste/215.npy")[meta["index"]]
        curves.append(
            dict(
                key=k,
                case=item["case"],
                law=item["law"],
                T=item["T"],
                t250=actual["250"],
                safe=safe["250"],
                p=actual["p"],
                margin=float(q[5]),
                recovery=(1 - d).tolist(),
            )
        )
    assert len(curves) == 2
    return curves


def verify():
    a, _, h = groups()
    c = read(ROOT / "Extra.json")
    out = {}
    for k, u in [
        ("trial", a),
        ("slow", [r for r in a if 6 <= (r["T"] or 0) < 8]),
        ("extra", c),
        ("archive", h),
    ]:
        rows = []
        for r in u:
            e = r["244"]
            if e:
                assert abs(e["at"] - r["250"]["at"]) <= 0.00001
                e = dict(e, t90=r["250"]["t90"])
            z = dict(r, safe=e)
            assert compare(z, "safe")[1] == compare(r, "244")[1]
            rows.append(z)
        out[k] = {n: report(rows, n) for n in ["244", "safe", "250"]}
    for r in read(ROOT / "Pareja.json"):
        ref = next(z for z in h if z["key"] == r["key"])
        assert ref["T"] == r["T"]
        for v, k in [("t250", "250"), ("safe", "244")]:
            assert bool(r[v]) == bool(ref[k])
        if ref["250"]:
            assert abs(r["t250"]["t90"] - ref["250"]["t90"]) < 0.001
        if ref["T"] is None:
            assert max(r["recovery"]) < 0.90 and r["safe"] is None
    return out


if __name__ == "__main__":
    if "--extraer" in sys.argv:
        data = pair()
        with (ROOT / "Pareja.json").open("x") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    a = verify()
    path = ROOT / "Reloj.json"
    if not path.exists():
        path.write_text(json.dumps(a, indent=1) + "\n")
    assert read(path) == a
    print(
        [
            (k, z["safe"]["valid"], z["safe"]["hit"], z["safe"]["fp"], z["safe"]["mae"])
            for k, z in a.items()
        ]
    )
