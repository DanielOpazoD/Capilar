"""Cifras exploratorias separadas de la confirmación adicional, sin dependencias de inferencia."""

import csv
import json
from collections import Counter
from unittest.mock import patch

import evaluar358 as analysis
from puntuacion358 import ROOT, read, score

MODES = ("base", "mezcla", "principal", "revision")
NAMES = {
    "examen": 640,
    "replica": 320,
    "regresion": 500,
    "adicional": 160,
    "control": 320,
    "transferencia": 320,
}


def load():
    groups = {}
    ids = set()
    keys = set()
    for tag, n in NAMES.items():
        rows = read(tag.capitalize() + "358R.csv")
        assert len(rows) == n
        assert ids.isdisjoint(r["seed"] for r in rows)
        ids.update(r["seed"] for r in rows)
        for r in rows:
            assert r["key"] not in keys
            keys.add(r["key"])
            r["stats"] = {m: score(r, m) for m in MODES}
            assert r["base_t"] == "" or (
                r["base_side"] == r["revision_side"]
                and r["base_at"] == r["revision_at"]
            )
            # Verificación independiente de la decisión de la revisión a partir de la tabla.
            if r["valid"] != "True":
                expected = "base"
            elif r["base_t"]:
                expected = "selector" if float(r["obs_optical"]) < -2 else "base"
            elif (
                abs(float(r["obs_t"]) - float(r["obs_clock"])) >= 0.5
                or max(float(r["obs_t"]), float(r["obs_clock"]), float(r["obs_high"]))
                >= 7.5
            ):
                expected = "base"
            else:
                expected = "amplia" if float(r["obs_optical"]) >= 2 else "principal"
            assert all(
                r["revision_" + s] == r[expected + "_" + s] for s in ("side", "at", "t")
            )
        groups[tag] = rows
    return groups


def diagnostics(group):
    keep = Counter()
    for r in group:
        if r["base_t"]:
            continue
        k = "control" if not r["T"] else "lenta" if float(r["T"]) >= 6 else "rápida"
        if r["revision_t"]:
            flag = "admisión nueva"
        elif r["route"] in ("registro", "frontera", "inestable", "sin avance"):
            flag = r["route"]
        elif r["route"] == "larga":
            flag = "duración prolongada"
        elif abs(float(r["obs_clock"]) - float(r["obs_t"])) >= 0.5:
            flag = "desacuerdo"
        elif max(float(r["obs_t"]), float(r["obs_high"])) >= 7.5:
            flag = "frontera"
        else:
            flag = "evidencia insuficiente"
        keep[k + " · " + flag] += 1
    return dict(keep)


def main():
    groups = load()
    initial = groups["examen"] + groups["replica"]
    old = groups["adicional"] + groups["regresion"]
    fresh = groups["control"] + groups["transferencia"]
    groups.update(nuevo=fresh, exploracion=initial, historia=old, previo=initial + old)
    for name in ["nuevo", "control", "transferencia", "exploracion", "historia"]:
        rr = groups[name]
        for l in analysis.LIGHTS:
            groups[name + "_" + l] = [r for r in rr if r["light"] == l]
        for i, (lo, hi) in enumerate(
            [(0, 3), (3, 6), (6, 7.5), (7.5, 8), (8, 10), (6, 8)]
        ):
            groups[name + "_" + str(i)] = [
                r for r in rr if r["T"] and lo <= float(r["T"]) < hi
            ]
        for value in ("True", "False"):
            groups[name + "_guante" + value] = [r for r in rr if r["glove"] == value]
    for k, v in list(groups.items()):
        if not k[-1].isdigit():
            groups["lentos_" + k] = [r for r in v if float(r["T"] or -1) >= 6]
    alerts = []
    for bank in NAMES:
        for r in groups[bank]:
            flags = {
                m: next(
                    (
                        k
                        for k in ("early", "controlFP", "under", "over")
                        if r["stats"][m].get(k)
                    ),
                    "",
                )
                for m in MODES
            }
            if any(flags.values()):
                alerts.append(
                    dict(
                        set=bank,
                        **{
                            k: r[k]
                            for k in ("seed", "key", "T", "case", "limit", "light")
                        },
                        **flags,
                    )
                )
    with (ROOT / "Alarmas358R.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(alerts[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(alerts)
    with patch.object(analysis, "MODES", MODES):
        stats = {k: analysis.report(d) for k, d in groups.items()}
        gate = {
            m: analysis.assess(
                dict(
                    stats,
                    examen=stats["control"],
                    replica=stats["transferencia"],
                    historia=stats["previo"],
                    lentos_examen=stats["lentos_control"],
                    lentos_replica=stats["lentos_transferencia"],
                ),
                m,
            )
            for m in ("principal", "revision")
        }
        intervals = {
            k: analysis.bootstrap(fresh, k == "lentos") for k in ("todos", "lentos")
        }
    result = {
        "groups": stats,
        "gate": gate,
        "bootstrap": intervals,
        "clock": analysis.clocks(fresh),
        "long8": analysis.prolonged(fresh),
        "reasons": diagnostics(fresh),
    }
    (ROOT / "Resultados358R.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return result


if __name__ == "__main__":
    print(main()["gate"])
