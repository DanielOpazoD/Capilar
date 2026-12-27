"""Localización descriptiva de errores después del examen. No recalibra la política."""

from verificar125 import ROOT, OUT, read, score, suffix
import json


def audit():
    pol = json.loads((ROOT / "r124/Politica.json").read_text())
    out = {}
    for k, tag in suffix.items():
        rr = read("Lecturas" + tag + ".json")
        extra = []
        for r in rr:
            if r["reason"] != "cruce adicional":
                continue
            d = r["diagnostic"]
            tier = int(d["tier"])
            s = score(r, r["event"])
            gap = d["rank"] - pol["cuts"][tier]
            assert gap > 0
            extra.append(
                dict(
                    hand=r["seed"],
                    slot=r["slot"],
                    tier=tier,
                    rank=d["rank"],
                    margin=gap,
                    truth=r["T"],
                    estimate=s["t"],
                    correct=s["hit"],
                    signedError=(s["t"] - r["T"]) if r["T"] else None,
                    belowPrevious=bool(tier and d["rank"] <= pol["cuts"][tier - 1]),
                )
            )
        out[k] = extra
    (OUT / "Aperturas.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )
    print("Cortes", pol["cuts"])
    for k, z in out.items():
        print(
            k, len(z), sum(v["correct"] for v in z), sum(v["belowPrevious"] for v in z)
        )
    slow = [r for z in out.values() for r in z if (r["truth"] or 0) >= 6]
    for group in [
        slow,
        [r for r in slow if r["truth"] < 8],
        [r for r in slow if r["truth"] >= 8],
    ]:
        print(
            len(group),
            sum(v["correct"] for v in group),
            sum(v["belowPrevious"] for v in group),
            sum(v["signedError"] > 0 for v in group),
            sum(v["signedError"] for v in group) / len(group) if group else None,
        )


if __name__ == "__main__":
    audit()
