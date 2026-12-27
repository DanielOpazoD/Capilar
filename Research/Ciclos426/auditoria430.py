"""Diagnóstico interno de la señal. No cambia ni reabre las decisiones."""

import json
from collections import Counter, defaultdict

import numpy as np

from metricas430 import HERE, read


def paired(rows):
    groups = defaultdict(dict)
    for r in rows:
        if r["case"] not in ("detenida", "llega"):
            continue
        group = groups[
            tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))
        ]
        assert r["case"] not in group
        group[r["case"]] = r
    assert len(groups) == 384
    pairs = [(g["llega"], g["detenida"]) for g in groups.values()]
    assert (
        sum(a["sha"] == b["sha"] for a, b in pairs)
        == json.loads((HERE / "Pixeles430b.json").read_text())["summary"]["all"][
            "sameFile"
        ]
    )
    out = {}
    for name, rr in [
        ("todas", pairs),
        ("7a8", [(a, b) for a, b in pairs if 7 <= float(a["T"]) < 8]),
        ("8a8.5", [(a, b) for a, b in pairs if float(a["T"]) >= 8]),
        ("18", [(a, b) for a, b in pairs if a["crf"] == "18"]),
        ("28", [(a, b) for a, b in pairs if a["crf"] == "28"]),
    ]:
        z = {}
        valid = [(a, b) for a, b in rr if int(a["valid"]) and int(b["valid"])]
        for k in [
            "rival",
            "shared423",
            "conjunto_zoneVote",
            "conjunto_event",
            "base426_event",
            "frontera_event",
            "compresion_event",
            "ambos_event",
        ]:
            dif = np.asarray([float(a[k]) - float(b[k]) for a, b in valid])
            tied = abs(dif) < 1e-5
            z[k] = {
                "n": len(valid),
                "ties": int(tied.sum()),
                "ordered": float(((dif >= 1e-5).sum() + 0.5 * tied.sum()) / len(valid))
                if valid
                else None,
                "brier": float(
                    np.mean(
                        [
                            ((1 - float(a[k])) ** 2 + float(b[k]) ** 2) / 2
                            for a, b in valid
                        ]
                    )
                )
                if valid
                else None,
            }
        out[name] = z
    return out


def rejected(rows):
    data = {}
    for k in range(4):
        block = [r for r in rows if int(r["band"]) == k and r["case"] == "llega"]
        assert len(block) == 96
        missed = [r for r in block if not r["stats"]["final"]]
        signals = {}
        for field in (
            "priorMedian",
            "median418",
            "median424",
            "fijo426",
            "conjunto_anchored",
            "conjunto_median",
            "frontera_median",
            "compresion_median",
            "ambos_median",
            "base426_median",
        ):
            err = np.asarray(
                [float(r[field]) - float(r["T"]) for r in block if int(r["valid"])]
            )
            signals[field] = {
                "n": len(err),
                "mae": float(abs(err).mean()),
                "bias": float(err.mean()),
            }
        data[k] = {
            "abstentions": len(missed),
            "why": dict(Counter(r["decision"] for r in missed)),
            "latent": signals,
        }
    return data


def residual(rows, curves):
    out = {}
    for band in ("llega", "detenida"):
        for crf in ("18", "28"):
            rr = [
                (curves[r["key"]], float(r["origin"]) - float(r["start"]))
                for r in rows
                if r["case"] == band and r["crf"] == crf and int(r["valid"])
            ]
            grid = np.arange(38) * 0.25 + 0.5
            # La red se alinea a la retirada observada, no a la salida exacta del simulador.
            target = (
                100
                * np.array(
                    [np.interp(grid + offset, grid, c["target"]) for c, offset in rr]
                )
                - 10
            )
            data = {}
            for name in ["prior", "multi", "gapTrace"]:
                a = np.array([c[name] for c, _ in rr])
                if name != "gapTrace":
                    a = 100 * a - 10
                rec = {}
                for key, i in [("8", 30), ("9.75", 37)]:
                    mask = abs(target[:, i]) <= 6
                    err = (a[:, i] - target[:, i])[mask]
                    rec[key] = {
                        "n": len(err),
                        "mae": float(np.abs(err).mean()),
                        "bias": float(err.mean()),
                        "opposite": int(
                            np.count_nonzero(
                                (a[mask, i] <= 0) != (target[mask, i] <= 1e-6)
                            )
                        ),
                    }
                data[name] = rec
            out[band + "_" + crf] = data
    return out


def optical(rows):
    x = json.loads((HERE / "Pixeles430b.json").read_text())["pairs"]
    lookup = {r["key"]: r for r in rows}
    out = {}
    for group in ["all", "18", "28"]:
        pairs = [a for a in x if group == "all" or str(a["crf"]) == group]
        truth = []
        risk = []
        alarmed = []
        answers = []
        for a in pairs:
            u, v = lookup[a["key"]], lookup[a["control"]]
            assert u["case"] == "llega" and v["case"] == "detenida"
            if not int(u["valid"]) or not int(v["valid"]):
                continue
            truth.append(int(a["sameThroughT90"]))
            risk.append([float(r["loss417"]) for r in (u, v)])
            alarmed.append(v["stats"]["final"].get("fp", 0))
            answers.append(u["stats"]["final"].get("answer", 0))
        t = np.array(truth)
        p = np.array(risk)
        # Cada riesgo corresponde a una sola película, el AUC promedia las dos direcciones.
        d = p[t == 1].flatten()[:, None] - p[t == 0].flatten()[None, :]
        out[group] = {
            "pairs": len(t),
            "lost": int(t.sum()),
            "brier": float(((p - t[:, None]) ** 2).mean()),
            "constant": float(t.var()),
            "auc": float(((d > 0) + 0.5 * (d == 0)).mean()) if d.size else None,
            "fpLost": int(t @ alarmed),
            "answersLost": int(t @ answers),
        }
    return out


def coding(rows):
    groups = defaultdict(dict)
    for r in rows:
        if r["case"] != "llega":
            continue
        key = tuple(r[k] for k in ("seed", "family", "light", "motion"))
        assert r["crf"] not in groups[key]
        groups[key][r["crf"]] = r
    assert len(groups) == 192
    out = {}
    for k in ("anterior", "prev424", "final"):
        a, b = [], []
        differences = []
        for pair in groups.values():
            r, s = pair["18"], pair["28"]
            a.append(r["stats"][k].get("useful", 0))
            b.append(s["stats"][k].get("useful", 0))
            if r[k + "_t"] and s[k + "_t"]:
                differences.append(abs(float(r[k + "_t"]) - float(s[k + "_t"])))
        out[k] = {
            "useful18": sum(a),
            "useful28": sum(b),
            "both": int(np.dot(a, b)),
            "common": len(differences),
            "meanDelta": float(np.mean(differences)) if differences else None,
        }
    return out


def transitions(rows):
    """Separar la ganancia por recalcular el tiempo de la debida a responder otros videos."""
    out = {}
    for label, left, right in [
        ("all", 0, 10),
        ("fast", 0, 6),
        ("slow", 6, 8),
        ("six", 6, 7),
        ("seven", 7, 8),
        ("late", 8, 10),
    ]:
        events = Counter()
        hands = defaultdict(set)
        for r in rows:
            if not r["T"] or not left <= float(r["T"]) < right:
                continue
            a, b = (r["stats"][k] for k in ("prev424", "final"))
            common = a.get("valid") and b.get("valid")
            category = (
                "common"
                if common
                else "new"
                if not a and b
                else "removed"
                if a and not b
                else "other"
            )
            events[category] += 1
            for name, v in (("424", a), ("430", b)):
                for k in ("valid", "joint", "useful", "under", "over", "long"):
                    events[category + "_" + name + "_" + k] += v.get(k, 0)
            diff = b.get("useful", 0) - a.get("useful", 0)
            if diff:
                change = "gain" if diff > 0 else "loss"
                events[category + "_" + change] += 1
                hands[category + "_" + change].add(r["seed"])
        out[label] = {
            "counts": dict(events),
            "hands": {k: len(v) for k, v in hands.items()},
        }
    return out


def shared(rows):
    """Dispersión pequeña en alarmas y efecto de una intervención de un segundo."""
    out = {}
    for label, mask in [
        ("all", lambda r: True),
        ("fp", lambda r: r["stats"]["final"].get("fp")),
        ("oldfp", lambda r: r["stats"]["prev424"].get("fp")),
        ("slow", lambda r: 6 <= float(r["T"] or 0) < 8),
        ("answered", lambda r: r["stats"]["final"].get("answer")),
        ("late", lambda r: float(r["T"] or 0) >= 8),
    ]:
        rr = [r for r in rows if int(r["valid"]) and mask(r)]
        effects = np.array([float(r["conjunto_clockEffect"]) for r in rr])
        out[label] = {
            "n": len(rr),
            "medianClockEffect": float(np.median(effects)) if len(rr) else None,
            "medianAbsClockEffect": float(np.median(abs(effects))) if len(rr) else None,
            "lowSpread": sum(float(r["conjunto_spread"]) <= 0.40 for r in rr),
            "lowBoth": sum(
                max(float(r["conjunto_spread"]), float(r["conjunto_anchorSD"])) <= 0.40
                for r in rr
            ),
            "underHalf423": sum(float(r["shared423"]) < 0.5 for r in rr),
            "aboveHalfShift": sum(
                abs(float(r["conjunto_clockEffect"])) >= 0.5 for r in rr
            ),
        }
    return out


if __name__ == "__main__":
    rr = read()
    result = {
        "transitions": transitions(rr),
        "pairs": paired(rr),
        "shared": shared(rr),
        "bands": rejected(rr),
        "residual": residual(rr, json.loads((HERE / "Curvas430.json").read_text())),
        "loss": optical(rr),
        "coding": coding(rr),
    }
    (HERE / "Auditoria430.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
