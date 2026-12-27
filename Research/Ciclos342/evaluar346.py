"""Reproducir los resultados desde las tablas sin modelos ni imágenes."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
MODES = ("base", "fecha", "estricto", "amplio", "libre")
BANDS = ("1,35–3", "3–6", "6–7,5", "7,5–8", "8–9,65")


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def average(a):
    a = list(a)
    return float(np.mean(a)) if a else None


def score(r, m):
    t = r[m + "_t"]
    if t == "":
        return {}
    if not r["T"]:
        return {"false": 1, "controlFP": 1}
    truth = float(r["T"])
    if float(r[m + "_at"]) + 1e-7 < float(r["start"]) + truth:
        return {"false": 1, "early": 1}
    side = int(r[m + "_side"])
    error = float(t) - truth
    same = side == (1 if truth >= 8 else -1)
    return {
        "valid": 1,
        "error": abs(error),
        "bias": error,
        "hit": int(abs(error) < 0.5),
        "joint": int(same and abs(error) < 0.5),
        "large": int(abs(error) >= 1),
        "under": int(side == -1 and truth >= 8),
        "over": int(side == 1 and truth < 8),
        "ambiguous": int(side == 0),
    }


def summary(rr, m):
    a = Counter()
    paired = []
    for r in rr:
        v = r["stats"][m]
        u = r["stats"]["base"]
        a.update(v)
        for f in ("false", "joint", "large"):
            a["added_" + f] += int(bool(v.get(f)) and not u.get(f))
            a["lost_" + f] += int(bool(u.get(f)) and not v.get(f))
        if v.get("valid") and u.get("valid"):
            paired.append([u["error"], v["error"]])
    counts = {
        k: a[k]
        for k in (
            "valid",
            "hit",
            "joint",
            "controlFP",
            "early",
            "false",
            "large",
            "under",
            "over",
            "ambiguous",
            "added_false",
            "lost_false",
            "added_joint",
            "lost_joint",
            "added_large",
            "lost_large",
        )
    }
    n = sum(bool(r["T"]) for r in rr)
    counts.update(
        n=n,
        controls=len(rr) - n,
        mae=a["error"] / a["valid"] if a["valid"] else None,
        bias=a["bias"] / a["valid"] if a["valid"] else None,
        common=len(paired),
        commonMAE=np.mean(paired, axis=0).tolist() if paired else [],
        alarmHands=len({r["seed"] for r in rr if r["stats"][m].get("false")}),
    )
    return counts


def metrics(rows, methods=MODES):
    return {m: summary(rows, m) for m in methods}


def bootstrap(rr, mode):
    # Para la rama principal, 1 recuperación y 2 controles de la misma mano.
    g = []
    for f in ("origen", "hill"):
        for b in range(5):
            subset = [r for r in rr if r["band"] == str(b) and r["family"] == f]
            hands = []
            for seed in sorted({r["seed"] for r in subset}):
                hand = [r for r in subset if r["seed"] == seed]
                assert len(hand) == 3 and sum(bool(r["T"]) for r in hand) == 1
                diff = [
                    sum(
                        r["stats"][mode].get(k, 0) - r["stats"]["base"].get(k, 0)
                        for r in hand
                    )
                    for k in ("joint", "valid", "false")
                ]
                hands.append(diff)
            assert len(hands) == 10
            g.append(hands)
    x = np.array(g)
    ix = np.random.default_rng(346).integers(10, size=(10000, 10, 10))
    d = x[np.arange(10)[None, :, None], ix].sum((1, 2))
    return {
        k: {
            "difference": int(x[:, :, i].sum()),
            "central95": np.percentile(d[:, i], [2.5, 97.5]).tolist(),
        }
        for i, k in enumerate(("joint", "valid", "false"))
    }


def physical(rr):
    observed = [r for r in rr if r["valid"] == "True"]
    act = [r for r in observed if r["T"]]
    changes = {}
    for name in ("clockRaw", "net_t", "oracle", "permuted"):
        e = [abs(float(r[name]) - float(r["T"])) for r in act]
        changes[name] = {"mae": average(e), "hit": sum(t < 0.5 for t in e), "n": len(e)}
    return {
        "registered": len(observed),
        "mae": {
            k: average(float(r[k]) for r in observed if r[k])
            for k in (
                "pair",
                "pair0",
                "color_flat",
                "color_outer",
                "color_phalanx",
                "color_fused",
                "chroma_flat",
                "chroma_outer",
                "chroma_phalanx",
                "chroma_fused",
                "latentError",
                "idealError",
            )
        },
        "pairs": sum(bool(r["pair"]) for r in observed),
        "onset": average(
            abs(float(r["estimated_start"]) - float(r["start"])) for r in act
        ),
        "potential": changes,
    }


def main():
    test = read("Examen346.csv")
    old = read("Archivo346.csv")
    assert len(test) == 500 and len(old) == 850
    assert len({r["key"] for r in test + old}) == 1350
    assert not {r["seed"] for r in test} & {r["seed"] for r in old}
    principal = [r for r in test if r["light"] != "base"]
    baseline = [r for r in test if r["light"] == "base"]
    legacy = [r for r in old if r["light"] == "perfil" and float(r["contrast"]) == 1]
    for r in test + old:
        r["stats"] = {
            m: score(r, m)
            for m in (MODES + ("directo", "trampa") if r["set"] == "examen" else MODES)
        }
        assert bool(r["base_t"]) == bool(r["fecha_t"])
        assert not r["estricto_t"] or r["base_t"]
        assert not r["estricto_t"] or float(r["estricto_at"]) == float(r["base_at"])
    slices = {
        "principal": principal,
        "sinRampa": baseline,
        "examen": test,
        "previo": legacy,
        "archivo": old,
    }
    for k in ("hill", "origen"):
        slices[k] = [r for r in principal if r["family"] == k]
    for k in ("gradiente", "rebote"):
        slices[k] = [r for r in principal if r["light"] == k]
    for key, v in [("guante", "True"), ("desnudo", "False")]:
        slices[key] = [r for r in principal if r["glove"] == v]
    for k in ("detenida", "nula"):
        slices[k] = [r for r in principal if r["case"] == k]
    slices["lentos"] = [r for r in principal if int(r["band"]) >= 2]
    result = {
        k: metrics(s, MODES + (("directo",) if s[0]["set"] == "examen" else ()))
        for k, s in slices.items()
    }
    assert (
        result["previo"]["base"]["false"] == 19
        and result["archivo"]["base"]["joint"] == 52
    )
    assert len(principal) == 300
    safety = {}
    for m in MODES:
        n = result["principal"][m]
        b = result["principal"]["base"]
        safe = (
            result["examen"][m]["added_false"] + result["archivo"][m]["added_false"]
            == 0
        )
        # Cada familia tiene 50 recuperaciones. Dos aciertos adicionales representan cuatro puntos.
        enough = all(
            result[k][m]["joint"] - result[k]["base"]["joint"] >= 2
            for k in ("origen", "hill")
        )
        safety[m] = {
            "noNew": safe,
            "improvesBoth": enough,
            "qualifies": bool(
                safe
                and enough
                and n["valid"] >= b["valid"]
                and n["mae"] is not None
                and n["mae"] < b["mae"]
            ),
        }
    summaryData = {
        "groups": result,
        "bands": [
            metrics([r for r in principal if r["band"] == str(i)]) for i in range(5)
        ],
        "names": BANDS,
        "intervals": {k: bootstrap(principal, k) for k in MODES[1:]},
        "optics": {
            k: physical(slices[k])
            for k in ("principal", "sinRampa", "gradiente", "rebote", "lentos", "nula")
        },
        "externalTrap": metrics(baseline, ("base", "estricto", "trampa")),
        "gate": safety,
    }
    analysis = []
    for r in test + old:
        fp = [m for m in MODES if r["stats"][m].get("false")]
        if fp:
            analysis.append(
                {
                    k: r[k]
                    for k in (
                        "set",
                        "seed",
                        "key",
                        "case",
                        "limit",
                        "family",
                        "light",
                        "T",
                    )
                }
                | {m: int(m in fp) for m in MODES}
            )
    with (ROOT / "Alarmas346.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(analysis[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(analysis)
    (ROOT / "Resultados346.json").write_text(
        json.dumps(summaryData, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return summaryData


if __name__ == "__main__":
    print(main()["gate"])
