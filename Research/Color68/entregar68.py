"""Unir exámenes íntegros. La calibración, las regresiones y los diagnósticos no cuentan como examen."""

import shutil
from collections import Counter, defaultdict

import numpy as np
from relevo67 import read

from banco68 import HERE, OUT, ROOT, TEST, save, sha
from decisiones68 import POLICY, manifest, proposal, ready
from evaluar68 import AUDIT, export, summarize
from inferir68 import groups
from optica68 import METHODS

EXTRA = ("historico", *AUDIT)
DEV = ("desarrollo67", "ajuste", "limites")
SERIES = (*DEV, *TEST, *EXTRA)


def load(k, s=""):
    return read(ROOT / f"{k}{s}.json")


def partitions():
    keys = set()
    hands = set()
    movies = set()
    parts = {}
    for k in (
        "entrena",
        "verifica",
        "ajuste",
        "limites",
        *TEST,
        *AUDIT,
        "puente",
        "desarrollo67",
        "historico",
    ):
        rows = load(k)
        hh = {r["seed"] for r in rows}
        kk = {r["key"] for r in rows}
        hashes = {r["sha"] for r in rows}
        assert len(kk) == len(rows) and not (keys & kk or hands & hh or movies & hashes), k
        keys.update(kk)
        hands.update(hh)
        movies.update(hashes)
        parts[k] = dict(
            hands=len(hh), clips=len(kk), unique=len(hashes), duplicates=len(kk) - len(hashes)
        )
    return parts


def optics(raw):
    rr = sum((load(k, "-errores") for k in TEST), [])
    assert len(rr) == len({r["key"] for r in rr})

    def average(rows):
        keys = [
            k
            for k in rr[0]
            if k.endswith(("_all", "_late")) or k.startswith("absolute_") or k == "fraction"
        ]
        return dict(n=len(rows), **{k: float(np.mean([r[k] for r in rows])) for k in keys})

    def twins(key):
        arms = [raw[k][key] for k in TEST]
        n = sum(v["n"] for v in arms)
        stats = {
            k: dict(
                mean=sum(v[k]["mean"] * v["n"] for v in arms) / n,
                greater=sum(v[k]["greater"] for v in arms),
                ties=sum(v[k]["ties"] for v in arms),
            )
            for k in (*METHODS, "p", "truth")
        }
        return dict(
            n=n,
            maxPreRGB=max(v["maxPreRGB"] for v in arms),
            maxPreQ=max(v["maxPreQ"] for v in arms),
            **stats,
        )

    return dict(
        all=average(rr),
        byCase={k: average([r for r in rr if r["case"] == k]) for k in sorted({v["case"] for v in rr})},
        pairs=twins("pairs"),
        slowPairs=twins("slowPairs"),
        effects=raw["factores"]["effects"],
    )


def phases():
    # Diagnóstico posfijación. El RGB objetivo y la fracción simulada solo pertenecen al evaluador.
    visits = defaultdict(list)
    for name in TEST:
        for _, seed, batch in groups(load(name)):
            with (
                np.load(ROOT / name / f"{seed}.npz") as f,
                np.load(ROOT / "puntos" / f"{seed}.npz") as p,
                np.load(ROOT / "color" / f"{seed}.npz") as net,
            ):
                visible = f["z"][..., 2] >= 0.5
                g = f["g"]
                goal = f["clean"]
                goal = goal - goal[:, :1]
                raw = p["pix"][:, :, :13] - p["rest"][:, None, :13]
                pred = net["delta"].mean(1)
                ok = p["ok"]
            for i, r in enumerate(batch):
                if not ok[i] or r["case"] not in ("lento", "gemelo", "corto", "detenido"):
                    continue
                deficit = g[i, :, 2]
                for a, b in ((0, 0.05), (0.05, 0.10), (0.10, 0.15), (0.15, 0.30), (0.30, 1.01)):
                    use = (
                        visible[i]
                        & ((deficit > a) & (deficit <= b) & (g[i, :, 1] >= g[i, :, 5]))[:, None]
                    )
                    if not use.any():
                        continue

                    # Una unidad de peso por vídeo y tramo, con independencia de su duración.
                    def err(x):
                        return float(np.abs(x[use] - goal[i][use]).mean())

                    visits[f"{a:.2f}-{b:.2f}"].append(
                        (err(raw[i]), err(pred[i]), float(np.abs(goal[i][use]).mean()))
                    )
    return {
        k: dict(
            n=len(v),
            camara=float(np.mean(v, axis=0)[0]),
            reconstruido=float(np.mean(v, axis=0)[1]),
            quieto=float(np.mean(v, axis=0)[2]),
        )
        for k, v in sorted(visits.items())
    }


def audit_rejections(rows, rule):
    stats = defaultdict(Counter)
    for k in TEST:
        for r, t in zip(rows[k], load(k, "-evidencia")["trials"], strict=True):
            assert r["key"] == t["key"]
            if r["T"] is None:
                continue
            v = t["votes"]
            if r["base"]["seconds"] is not None:
                why = "previo"
            elif not all(v):
                why = "ventana"
            elif not all(ready(a) for a in v):
                why = "datos"
            elif not (e := proposal(v, rule)):
                why = "concordancia"
            elif e["score"] <= rule["above"]:
                why = "margen"
            else:
                why = "aceptado"
            assert r["new"] == (why == "aceptado")
            stats[r["case"]][why] += 1
    return {k: dict(v) for k, v in stats.items()}


def main():
    cfg = read(POLICY)
    assert manifest() == cfg["sources"]
    parts = partitions()
    rows = {k: load(k, "-lecturas") for k in SERIES}
    checked = {k: load(k, "-reproduccion") for k in SERIES}
    metrics = {k: load(k, "-rendimiento") for k in SERIES}
    trials = sum((rows[k] for k in TEST), [])
    pooled = summarize(trials)
    added = [v for v in trials if v["new"]]
    assert all(
        r["base"] == r["color"] and r["previousAt"] == r["at"] and r["onset"] == r["previousOnset"]
        for r in trials
        if r["base"]["seconds"] is not None
    )
    assert all(checked[k]["decoded"] == len(rows[k]) for k in TEST)
    assert all(checked[k]["added"] == sum(x["new"] for x in rows[k]) for k in SERIES)
    raw = {k: load(k, "-optica") for k in (*TEST, "factores", "verifica", "limites", "ajuste")}
    rgb = optics(raw)
    rgb["byDeficit"] = phases()
    causal = load("Causal")
    rechecked = load("Independencia")
    criteria = dict(
        calibration=cfg["active"],
        colorChange=rgb["all"]["reconstruido_all"]
        < min(rgb["all"]["camara_all"], rgb["all"]["quieto_all"]),
        preserved=pooled["previous"] == sum(v["base"]["seconds"] is not None for v in trials),
        noNewFP=all(not metrics[k]["newFP"] for k in SERIES),
        moreCoverage=pooled["total"]["color"]["valid"] > pooled["total"]["base"]["valid"],
        slowCoverage=pooled["slow"]["color"]["valid"] > pooled["slow"]["base"]["valid"],
        slowHits=pooled["slow"]["color"]["hit"] > pooled["slow"]["base"]["hit"],
        globalError=pooled["total"]["color"]["mae"] <= pooled["total"]["base"]["mae"],
        replay=all(not v["mismatches"] and v["samePrefix"] == v["added"] for v in checked.values()),
        causal=max(causal["modified"], causal["truncated"], causal["short"]) < 0.002
        and len(set(rechecked)) == 32,
    )
    result = dict(
        recommend=all(criteria.values()),
        criteria=criteria,
        policySHA=sha(POLICY),
        partitions=parts,
        overall=pooled,
        rejections=audit_rejections(rows, cfg["rule"]),
        optics=rgb,
        byBank=metrics,
        rawOptics=raw,
        matches=checked,
        causal=causal,
        regenerated=len(rechecked),
        added=[
            dict(
                group=r["group"],
                case=r["case"],
                seed=r["seed"],
                T=r["T"],
                t90=r["color"]["seconds"],
                error=r["color"]["error"],
                at=r["at"] - r["onset"],
                atTrue=r["at"] - r["start"],
            )
            for r in added
        ],
    )
    save(HERE / "Resultados.json", result)
    OUT.mkdir(exist_ok=True, parents=True)
    export(OUT / "Evaluacion-68.csv", trials)
    for file in (
        "Resultados.json",
        "Politica.json",
        "Entrenamiento.json",
        "Plan.md",
        "Reloj.md",
        "Nube.json",
    ):
        shutil.copy2(HERE / file, OUT / file)
    if (HERE / "README.md").exists():
        shutil.copy2(HERE / "README.md", OUT / "Estudio.md")
    print(criteria)
    for name in ("total", "slow"):
        print(name, pooled[name]["base"], pooled[name]["color"])
    print(pooled["added"], result["rejections"])


if __name__ == "__main__":
    main()
