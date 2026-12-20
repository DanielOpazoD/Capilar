"""Diagnóstico posterior al cierre. No ajusta ni sustituye al candidato."""

import numpy as np
from campo96 import ROOT, CACHE, read, write, profiles, truth
from motor import observations
from motor96 import fixed, inference
from rescate96 import indicators


def diagnose():
    folder = ROOT / "r101"
    bad = read(folder / "Dictamen.json")["main"]["falseCases"]
    assert len(bad) == 1
    seed = bad[0]["seed"]
    meta = read(CACHE / "101/prueba" / f"{seed}.json")
    cases = {r["key"]: r for r in read(folder / "Lecturas.json")}
    rr, x, v, prior = profiles(101)
    rec = [r for r in rr if r["idx"] is not None and r["seed"] == seed]
    gt, g = truth(101, rec)
    a = observations(rr, x, v, prior)
    nets, p, module = fixed(97)
    out = inference(module, nets, a)
    score, dates, ok = module.evidence(a, out)
    u = indicators(a, out)
    c = np.median(out[2], axis=1)
    results = []
    for j, r in enumerate(rec):
        i = r["idx"]
        l = cases[r["key"]]
        t = meta[r["slot"]]
        assert t["key"] == r["key"]
        results.append(
            dict(
                slot=r["slot"],
                key=r["key"],
                state=l["mode"],
                truth=l["T"],
                origin=l["start"],
                output=l["event"],
                ceiling=t["ceiling"],
                tintStart=t.get("artifactStart82"),
                duration=t.get("artifactDuration82"),
                paired=t.get("paired82"),
                firstDifference=t.get("firstDifference82"),
                trueTail=float(gt[j, -3:].mean()),
                colorMAE=float(16 * np.abs(g[j] - c[i]).mean()),
                colorTailMAE=float(16 * np.abs(g[j, -3:] - c[i, -3:]).mean()),
                eligible=bool(ok[i]),
                score=float(score[i, p["route"]]),
                clock=float(dates[i, p["clock"]]),
                **{
                    n: float(u[n][i])
                    for n in (
                        "tail",
                        "residual",
                        "scatter",
                        "uncertainty",
                        "low",
                        "width",
                        "agreement",
                        "ready",
                    )
                },
            )
        )
    allrows = [r for r in rr if r["idx"] is not None]
    assert [r["idx"] for r in allrows] == list(range(len(allrows)))
    deficit, _ = truth(101, allrows)
    lookup = {(r["seed"], r["slot"]): r["idx"] for r in allrows}
    paired = {}
    for slot in (8, 9):
        ids = [
            (i, lookup[k, slot])
            for (k, m), i in lookup.items()
            if m == 3 and (k, slot) in lookup
        ]
        first, changed = np.array(ids).T
        assert len(ids) == 96 and np.array_equal(deficit[first], deficit[changed])
        tail = u["tail"]
        vote = score[:, p["route"]]
        paired[str(slot)] = dict(
            hands=len(ids),
            meanDeficitShift=float((tail[changed] - tail[first]).mean()),
            belowTenBase=int((tail[first] < 0.1).sum()),
            belowTenChanged=int((tail[changed] < 0.1).sum()),
            newBelowTen=int(((tail[first] >= 0.1) & (tail[changed] < 0.1)).sum()),
            medianVoteShift=float(np.median(vote[changed] - vote[first])),
            newEligible=int((~ok[first] & ok[changed]).sum()),
            newAboveCut=int(
                (
                    ~(ok[first] & (vote[first] > p["cut"]))
                    & ok[changed]
                    & (vote[changed] > p["cut"])
                ).sum()
            ),
        )
    print(paired)
    write(
        folder / "Falso.json",
        dict(seed=seed, policy97=p, variants=results, paired=paired),
    )
    for r in results:
        print(
            r["slot"],
            *[
                round(r[k], 4)
                for k in [
                    "trueTail",
                    "tail",
                    "residual",
                    "score",
                    "clock",
                    "colorTailMAE",
                ]
            ],
            r["eligible"],
        )


if __name__ == "__main__":
    diagnose()
