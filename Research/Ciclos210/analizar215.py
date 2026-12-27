"""Atribución posterior de cambios, sin modificar la política congelada."""

from comparar215 import ROOT, read, report, compare, matched, strata, auc, ece
import numpy as np
import json


def performance(rows):
    observed = [r for r in rows if "score214" in r]
    accepted = [r for r in observed if np.isfinite(compare(r, "214")[0])]
    error = [r for r in accepted if compare(r, "214")[0] >= 0.5]
    positive = [r for r in rows if r["T"] is not None]
    missed = [r for r in observed if r["T"] is not None and not r["214"]]
    stats = dict(
        positive=len(positive),
        profiles=len(observed),
        positiveLost=sum("score214" not in r for r in positive),
        early=sum(r["214"]["t90"] < r["T"] for r in error),
        errors=len(error),
        late=sum(r["214"]["t90"] > r["T"] for r in error),
        missed=len(missed),
        missedHit=sum(abs(r["proposal214"] - r["T"]) < 0.5 for r in missed),
        missedLarge=sum(abs(r["proposal214"] - r["T"]) >= 1 for r in missed),
        startMAE=float(np.mean([abs(r["214"]["onset"] - r["start"]) for r in accepted]))
        if accepted
        else None,
        onsetStillWrong=sum(
            abs(r["214"]["onset"] + r["214"]["t90"] - r["start"] - r["T"]) >= 0.5
            for r in error
        ),
        changes={k: matched(rows, k) for k in ["202", "208"]},
    )
    if observed:
        p = 1 / (1 + np.exp(-np.array([r["score214"][0] for r in observed])))
        event = np.array([r["T"] is not None for r in observed])
        stats.update(brier=float(np.mean((p - event) ** 2)), ece=ece(p, event))
        if event.any() and (~event).any():
            stats.update(auc=auc(p, event))
    return stats


def audit():
    rows = read(ROOT / "Lecturas.json")
    panels = read(ROOT / "Compresion.json")
    scenes = read(ROOT / "frontera/Escenas.json")
    out = {k: performance(v) for k, v in strata(rows).items()}
    out["paired"] = {}
    for name, panel in panels.items():
        same = []
        for i, scene in enumerate(scenes):
            a = panel[i * 4]
            assert a["key"] == scene["clips"][0]["key"]
            for j in [1, 2, 3]:
                b = panel[4 * i + j]
                if scene["copies"][name]["first"]["0" + str(j)] is None:
                    assert bool(a["214"]) == bool(b["214"])
                    if a["214"]:
                        assert abs(a["214"]["t90"] - b["214"]["t90"]) < 0.001
                    same.append(a["seed"])
        out["paired"][name] = dict(
            equalHands=len(set(same)),
            equalPairs=len(same),
            accepted=sum(bool(r["214"]) and r["seed"] in same for r in panel),
        )
    out["false"] = []
    for name, group in dict(
        main=rows,
        **panels,
        p203=read(ROOT / "Historico203.json"),
        p209=read(ROOT / "Historico209.json"),
        old=read(ROOT / "Regresion.json"),
    ).items():
        for r in group:
            if compare(r, "214")[1]:
                out["false"].append(
                    dict(
                        bank=name,
                        key=r["key"],
                        estimate=r["214"]["t90"],
                        previous=[k for k in ("202", "208") if r[k]],
                    )
                )
    out["historical"] = [
        {k: r[k] for k in ("key", "202", "208", "214")}
        for r in read(ROOT / "Historico203.json")
        if compare(r, "202")[1]
    ]
    return out


if __name__ == "__main__":
    results = audit()
    path = ROOT / "Analisis.json"
    if not path.exists():
        path.write_text(
            json.dumps(results, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
        )
    assert read(path) == results
    print(
        "Perfiles",
        results["total"]["profiles"],
        "Falsos del 214",
        len(results["false"]),
    )
