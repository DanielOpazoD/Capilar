"""Contrastes emparejados. El denominador del lector incluye las pérdidas de registro."""

import numpy as np, torch
from bancos150 import ROOT, CACHE, read, write
from verificar155 import stats, score, methods
from lector142 import optical
from inferir152 import infer

labels = ["crf27", "crf18", "hevc10", "rgb0"]
folder = CACHE / "codec"
target = ROOT / "r150"


def bootstrap(delta, seed=7150):
    hands = np.asarray(delta).reshape(-1, 2).sum(1)
    rng = np.random.default_rng(seed)
    values = hands[rng.integers(len(hands), size=(10000, len(hands)))].mean(1)
    return dict(
        change=int(hands.sum()),
        points=(100 * np.quantile(values, [0.025, 0.975])).tolist(),
    )


def describe(a):
    if not len(a):
        return None
    a = np.asarray(a, dtype=float)
    return dict(
        n=len(a),
        mean=float(a.mean()),
        p50=float(np.median(a)),
        p95=float(np.quantile(a, 0.95)),
        peak=float(a.max()),
    )


def read_rows(k, keys):
    path = (
        ROOT / "r155/LecturasEstres.json"
        if k == "crf27"
        else target / f"Lecturas{k}.json"
    )
    mapping = {r["key"]: r for r in read(path)}
    return [mapping[t] for t in keys]


def samples(keys, k):
    bank = CACHE / "estres" if k == "crf27" else folder / k
    raw = []
    for key in keys:
        with np.load(bank / "raw" / (key + ".npz")) as a:
            raw.append(a["x"])
    return np.stack(raw)


def fixed(keys, k):
    raw = []
    for key in keys:
        with np.load(folder / "fijo" / (key + ".npz")) as a:
            raw.append(a[k])
    return np.stack(raw)


def functions(a):
    x = optical(a)
    x[:, :, :172] = 0
    z = infer(x, False, False)
    return z["level"][:, :, -3:].mean(2)


def signal(a):
    v = a[:, :, :127].astype(float)
    rg = (v[:, :, :, 0] - v[:, :, :, 1]).mean(2)
    return rg[:, 1:] - rg[:, :1]


def compare(a, b, da, db):
    gap = signal(a) - signal(b)
    return dict(
        absRG=describe(np.abs(gap).mean(1)),
        driftRG=describe(np.ptp(gap, axis=1)),
        lastRG=describe(abs(gap[:, -3:].mean(1))),
        absLevel=abs(da - db).mean(0).tolist(),
    )


def main():
    torch.set_num_threads(1)
    metadata = read(target / "Codec.json")
    keys = [key for d in metadata for key in d["keys"]]
    assert len(set(keys)) == len(keys) == 192
    data = {k: read_rows(k, keys) for k in labels}
    for rows in data.values():
        for i, (r, src) in enumerate(zip(rows, data["crf27"], strict=True)):
            assert (i % 2 == 1) == (r["T"] is None)
            assert all(
                r[j] == src[j]
                for j in ("key", "seed", "slot", "T", "start", "glove", "camera")
            )
    same = [
        t
        for i, t in enumerate(keys)
        if all(data[k][i]["idx"] is not None for k in labels)
    ]
    pure = samples(same, "rgb0")
    np.testing.assert_array_equal(pure, fixed(same, "rgb0"))
    reference = functions(pure)
    original = data["crf27"]
    out = dict(common=len(same), clips=len(keys), results={})
    traces = {}
    for k, rr in data.items():
        a = samples(same, k)
        b = fixed(same, k)
        da, db = functions(a), functions(b)
        traces[k] = dict(
            zip(
                same,
                [
                    dict(
                        free=signal(a[i : i + 1])[0].tolist(),
                        fixed=signal(b[i : i + 1])[0].tolist(),
                    )
                    for i in range(len(a))
                ],
                strict=True,
            )
        )
        paired = [
            (r, s)
            for r, s in zip(rr, original, strict=True)
            if r["event"] and s["event"]
        ]
        both = [
            (r, s) for r, s in zip(rr, data["rgb0"], strict=True) if r["key"] in same
        ]
        base = [score(r, r["event"]) for r in original]
        new = [score(r, r["event"]) for r in rr]

        def delta(metric):
            return bootstrap(
                [
                    int(b[metric]) - int(a[metric])
                    for a, b in zip(base, new, strict=True)
                ]
            )

        variants = [x["variants"][k] for x in metadata]
        readings = {m: stats(rr, m) for m in methods}
        fp = set(readings["event"]["fpKeys"])
        out["results"][k] = dict(
            all=readings,
            untracked=sum(r["idx"] is None for r in rr),
            new={m: sorted(fp - set(readings[m]["fpKeys"])) for m in methods[:-1]},
            newVs27=sorted(fp - set(stats(original, "event")["fpKeys"])),
            pairsLost=sum(d["different"] == 0 for d in variants),
            pixelMAE=describe([u["rgbMAE"] for d in variants for u in d["details"]]),
            bytes=sum(u["bytes"] for d in variants for u in d["details"]),
            addedVs27=sum(
                not s["event"] and bool(r["event"]) for r, s in zip(rr, original)
            ),
            lostVs27=sum(
                not r["event"] and bool(s["event"]) for r, s in zip(rr, original)
            ),
            sameT90=describe(
                [abs(r["event"]["t90"] - s["event"]["t90"]) for r, s in paired]
            ),
            sameTracking=stats([r for r, s in both], "event"),
            onsetVsRGB=describe([abs(r["onset"] - s["onset"]) for r, s in both]),
            coverageVs27=delta("valid"),
            hitsVs27=delta("hit"),
            fixed=compare(b, pure, db, reference),
            free=compare(a, pure, da, reference),
            tracking=compare(a, b, da, db),
        )
        print(k, readings["event"], flush=True)
    write(target / "Comparacion.json", out)
    write(folder / "traces.json", traces)


if __name__ == "__main__":
    main()
