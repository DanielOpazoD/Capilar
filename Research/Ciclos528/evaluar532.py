import json
import numpy as np
from rutas532 import HERE
from politica532 import run


def encode(obj):
    return (
        json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2, default=float)
        + "\n"
    )


def pack(tags, path):
    from datos530 import b, read_groups, WORK

    x, meta = read_groups(*tags)
    ref = np.concatenate(
        [np.load(WORK / f"rest/{i}.npz")["ref"] for g in tags for i in b.GROUPS[g]]
    )
    assert (
        len(meta) == len(x) == len(ref)
        and len(set(r["seed"] for r in meta)) == len(x) // 9
    )
    np.savez_compressed(path, x=x, ref=ref, meta=json.dumps(meta))


def measure(rows, name):
    known = [r for r in rows if r["T"] and r["T"] <= r["available"]]
    neg = [r for r in rows if not r["T"]]
    trunc = [r for r in rows if r["T"] and r["T"] > r["available"]]
    sent = lambda r: r.get(name) is not None
    err = [abs(r[name] - r["T"]) for r in known if sent(r)]
    return dict(
        visible=len(known),
        numbers=len(err),
        correct=sum(int(e < 0.5) for e in err),
        hands=len({r["seed"] for r in known if sent(r)}),
        mae=float(np.mean(err)) if err else None,
        controls=len(neg),
        fp=sum(map(sent, neg)),
        truncated=len(trunc),
        premature=sum(map(sent, trunc)),
    )


def evaluate(path):
    with np.load(path) as f:
        x, ref, meta = f["x"], f["ref"], json.loads(str(f["meta"]))
    info = [dict(quality=r["quality"]) for r in meta]
    out = run(x, info, ref)
    rows = [dict(**r, **v) for r, v in zip(meta, out)]
    # Los lectores 381 y 526 no tienen salida puntual habilitada en este intervalo.
    assert max(r["pre"] + r["available"] for r in rows) < 4.15
    reports = {
        k: measure(rows, k)
        for k in "526 raw ratio clean paired ensemble curve primary backup".split()
    }
    reports["signal"] = {
        c: [
            sum(r["signal"] for r in rows if r["case"] == c),
            sum(r["case"] == c for r in rows),
        ]
        for c in ["llega", "detenida", "nula"]
    }
    reports["onset"] = dict(
        mae=np.mean([abs(r["onset"] - r["pre"]) for r in rows]),
        within100ms=sum(abs(r["onset"] - r["pre"]) <= 0.10001 for r in rows),
        n=len(rows),
    )
    reports["identical"] = sum(
        np.array_equal(x[i], x[i + 3]) for i in range(len(rows)) if i % 9 < 3
    )
    reports["byCodec"] = {
        str(c): {
            k: measure([r for r in rows if r["crf"] == c], k)
            for k in ["primary", "backup"]
        }
        for c in (0, 18, 28)
    }
    return rows, reports


if __name__ == "__main__":
    import sys

    dev = "--dev" in sys.argv
    p = HERE / ("Ajuste532.npz" if dev else "Examen532.npz")
    if not dev:
        from sellar532 import verify

        verify()
    if "--pack" in sys.argv:
        pack(["validacion", "desarrollo"] if dev else ["examen", "replica", "extra"], p)
    rows, report = evaluate(p)
    if not dev:
        (HERE / "Evaluacion532.json").write_text(encode(rows))
        from perturbaciones532 import stress

        report["stress"] = stress(p)
    (HERE / ("Desarrollo532.json" if dev else "Resultados532.json")).write_text(
        encode(report)
    )
    print(encode({k: report[k] for k in ["primary", "backup", "signal", "onset"]}))
