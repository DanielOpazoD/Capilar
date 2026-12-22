"""Auditar los relojes, los controles y el intervalo sin recalibrar el lector."""

import csv, json, sys
import numpy as np
from metricas287 import ROOT, compare, read, report
from comparar287 import groups


def store(name, obj):
    path = ROOT / name
    if not path.exists():
        path.write_text(
            json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
            + "\n"
        )
    assert read(path) == obj


def truth():
    from rutas282 import T

    signals = {}
    for home, label in [
        (T, "173"),
        (T, "deriva"),
        (T, "estres"),
        (T / "confirmacion", "estres"),
    ]:
        with np.load(home / "banco/luz" / (label + ".npz")) as f:
            signals.update(
                {
                    str(k): np.rint(10000 * (1 - x)).astype(int).tolist()
                    for k, x in zip(f["keys"], f["canonical"], strict=True)
                }
            )
    assert len(signals) == 2304
    store("Referencia287.json", signals)


def saved(rows):
    return [r for r in rows if np.isfinite(compare(r, "286")[0])]


def intervals(rows):
    accepted = saved(rows)
    cover = []
    hands = {}
    widths = []
    for a in accepted:
        s = a["286"]
        assert 0 <= s["lo"] <= s["t90"] <= s["hi"] <= 9.9
        ok = s["lo"] <= a["T"] <= s["hi"]
        widths.append(s["hi"] - s["lo"])
        cover.append(ok)
        hands.setdefault(a["seed"], []).append(ok)
    return dict(
        n=len(cover),
        inside=sum(cover),
        hands=len(hands),
        allInside=sum(map(all, hands.values())),
        medianWidth=float(np.median(widths)) if widths else None,
        underOne=sum(w < 1 for w in widths),
    )


def diagnose(rows, signals):
    slow = [r for r in rows if 6 <= (r["T"] or 0) < 8]
    cases = saved(slow)
    added = [r for r in rows if r["286"] and not r["244"]]
    same = [r for r in rows if r["244"]]
    assert all(
        r["286"] and abs(r["244"]["t90"] - r["286"]["t90"]) < 1.0e-6 for r in same
    )

    def single(r):
        return dict(
            seed=r["seed"],
            key=r["key"],
            truth=r["T"],
            t=r["286"]["t90"],
            base=r["retro"][0],
            lower=r["286"]["lo"],
            upper=r["286"]["hi"],
            fp=bool(compare(r, "286")[1]),
            comparators=[k for k in ["256", "262", "274", "280"] if r[k]],
        )

    def paired(df):
        ids = {r["seed"] for r in df}

        def delta(h):
            return sum(
                int(compare(r, "286")[0] < 0.50) - int(compare(r, "244")[0] < 0.50)
                for r in df
                if r["seed"] == h
            )

        values = list(map(delta, ids))
        return dict(
            hands=len(ids),
            better=sum(z > 0 for z in values),
            worse=sum(z < 0 for z in values),
        )

    def mean(d):
        return float(np.mean(d)) if len(d) else None

    def bias(df):
        rows = [r for r in df if "curves" in r]
        optical, neural, combined, corrected = [[] for _ in range(4)]
        axis = 0.5 + np.arange(38) / 4
        for r in rows:
            t = r["origin"] - r["start"] + axis
            values = np.interp(t, axis, signals[r["key"]]) / 100
            zone = (values >= 80) & (values <= 98) & (t >= axis[0]) & (t <= axis[-1])
            if not zone.any():
                continue
            for k, errors in zip(
                ["optical", "absolute", "fused", "corrected"],
                [optical, neural, combined, corrected],
            ):
                errors.append(np.mean((np.array(r["curves"][k]) / 100 - values)[zone]))
        opt, net = np.asarray(optical), np.asarray(neural)
        return dict(
            n=len(opt),
            sameDirection=int(
                ((opt * net > 0) & (np.minimum(abs(opt), abs(net)) >= 2)).sum()
            ),
            narrowDisagreement=int(
                (
                    (opt * net > 0)
                    & (np.minimum(abs(opt), abs(net)) >= 2)
                    & (abs(opt - net) < 1)
                ).sum()
            ),
            meanAbsBiasBefore=mean(np.abs(combined)),
            meanAbsBiasAfter=mean(np.abs(corrected)),
        )

    def change(r):
        a = r["286"]
        return a["t90"] + a["onset"] - r["start"] - r["T"]

    misses = [r for r in cases if compare(r, "286")[0] >= 0.5]
    bands = {}
    for start in [6.0, 6.5, 7.0, 7.5]:
        pool = [r for r in slow if start <= r["T"] < start + 0.5]
        bands[str(start)] = {k: report(pool, k) for k in ("244", "280", "286")}
    controls = [r for r in rows if not r["T"]]
    stopped = [r for r in controls if 8600 <= max(signals[r["key"]]) < 9000]
    first = {}
    for r in slow:
        if not r["286"]:
            first[r["via"]] = first.get(r["via"], 0) + 1
    return dict(
        extra=list(map(single, added)),
        byHand=paired(slow),
        first=first,
        bands=bands,
        intervals=intervals(slow),
        allIntervals=intervals(rows),
        newIntervals=intervals([r for r in slow if not r["244"]]),
        bias=bias(slow),
        publishedBias=bias(cases),
        controlBias=bias(stopped),
        missBias=bias(misses),
        misses=len(misses),
        ifTrueStart=sum(abs(change(r)) >= 0.5 for r in misses),
        early=sum(r["286"]["t90"] < r["T"] for r in misses),
        inRangeControls=report(stopped, "286"),
    )


def main():
    a, b, h, _ = groups()
    sig = read(ROOT / "Referencia287.json")
    assert sorted(sig) == sorted(r["key"] for r in a + b)
    assert all(len(v) == 38 for v in sig.values())
    for r in a + b:
        if "curves" in r:
            assert len(r["retro"]) == 28 and all(
                len(c) == 38 for c in r["curves"].values()
            )
    x, y = diagnose(a, sig), diagnose(b, sig)
    totals = diagnose(a + b, sig)
    allnew = [r for r in a + b + h if r["286"] and not r["244"]]
    with (ROOT / "Adicionales.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "banco",
                "clave",
                "mano",
                "T90_programado",
                "T90_286",
                "inferior",
                "superior",
                "FP",
                "error_absoluto",
                "T90_256",
                "T90_280",
            ]
        )
        for label, rows in [("examen", a), ("confirmación", b), ("archivo", h)]:
            for r in rows:
                if not r["286"] or r["244"]:
                    continue
                err, fp = compare(r, "286")
                w.writerow(
                    [
                        label,
                        r["key"],
                        r["seed"],
                        r["T"],
                        r["286"]["t90"],
                        r["286"]["lo"],
                        r["286"]["hi"],
                        int(fp),
                        None if fp else err,
                        *[r[k]["t90"] if r[k] else None for k in ["256", "280"]],
                    ]
                )
    res = read(ROOT / "Resultado.json")
    noise = read(ROOT / "Deriva287.json")
    false = {
        mode: [r["key"] for r in noise if r[mode]["286"]]
        for mode in ["neutral", "ramp"]
    }
    passed = res["decisions"]["286"]["passed"] and not any(false.values())
    store(
        "Informe287.json",
        dict(
            main=x,
            confirm=y,
            combined=totals,
            added=report(allnew, "286"),
            archive=intervals([r for r in h if 6 <= (r["T"] or 0) < 8]),
            negative=false,
            passed=passed,
        ),
    )
    print("Intervalos lentos", totals["intervals"], "supera protocolo", passed)


if __name__ == "__main__":
    if "--generar" in sys.argv:
        truth()
    main()
