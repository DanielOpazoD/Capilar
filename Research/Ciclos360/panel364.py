"""Generar una página sin conexión con las decisiones y trayectorias sintéticas."""

import csv
import json

from metricas364 import HERE, read


def compression():
    with (HERE / "Extremos364.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 288
    result = []
    for k in sorted({int(r["crf"]) for r in rows}):
        group = [r for r in rows if int(r["crf"]) == k]
        assert len(group) == 48
        equal = [r for r in group if r["differentFrames"] == "0"]

        def flag(r):
            return float(r["risk_llega"] or -1) >= 0.65

        result.append(
            {
                "crf": k,
                "pairs": len(group),
                "equal": len(equal),
                "same": sum(r["equalFile"] == "True" for r in group),
                "risk": sum(flag(r) for r in group),
                "warn": sum(flag(r) for r in equal),
                "missing": sum(not r["risk_llega"] for r in group),
            }
        )
    return result


def main():
    data = json.loads((HERE / "Resultados364.json").read_text())
    data["extra"] = compression()
    clips = []
    pairs = {}
    for name in ("Examen", "Replica", "Factor", "Estres"):
        curves = json.loads((HERE / (name + "Curvas364.json")).read_text())
        for r in read(name):
            obs = {
                k: r[k]
                for k in (
                    "seed",
                    "light",
                    "case",
                    "limit",
                    "T",
                    "family",
                    "motion",
                    "crf",
                    "reason",
                    "codec",
                    "bank",
                    "glove",
                    "m_start",
                    "start",
                )
            }
            for k in ("base", "mezcla", "revision", "principal", "amplia"):
                obs[k] = [r[k + "_t"], r[k + "_side"]]
            s, b = r["stats"]["principal"], r["stats"]["base"]
            obs["flags"] = {
                "all": True,
                "new": s.get("joint") and not b.get("joint"),
                "stop": b.get("fp") and not s.get("fp"),
                "false": s.get("fp"),
                "late": s.get("long"),
                "side": s.get("under") or s.get("over"),
                "newSide": (s.get("under") and not b.get("under"))
                or (s.get("over") and not b.get("over")),
                "miss": r["T"] and float(r["T"]) >= 8 and not s.get("long"),
                "loss": r["reason"] == "detalle insuficiente",
                "challenge": r["amplia_side"] == "1" and not r["principal_side"],
            }
            obs["curves"] = curves.get(r["key"])
            if name in ("Factor", "Estres"):
                key = tuple(r[k] for k in ("seed", "family", "motion", "light", "crf"))
                assert r["case"] not in pairs.setdefault(key, {})
                pairs[key][r["case"]] = len(clips)
                obs["progress"] = r["finish"]
                obs["flags"]["twins"] = r["case"] == "llega"
            clips.append(obs)
    assert len(pairs) == 342
    for pair in pairs.values():
        a, b = pair["llega"], pair["detenida"]
        clips[a]["other"] = b
        clips[b]["other"] = a
    data["clips"] = clips
    raw = json.dumps(
        data, allow_nan=False, ensure_ascii=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    (HERE / "Capilar364.html").write_text(
        (HERE / "panel.html.in").read_text().replace("__DATA__", raw)
    )


if __name__ == "__main__":
    main()
