"""Control de concentración. ¿Ayuda mirar el vídeo frente a moverse siempre al centro?"""

from collections import Counter
import json
from metricas490 import mark, compare, band
from rutas490 import HERE


def central(r):
    """Misma base que 489T, sin imagen adicional ni información del tiempo real."""
    p = r["478R"]
    if not p or p["side"] == 1 or p["t"] < 6.5:
        return p
    return dict(p, t=p["t"] + max(-0.30, min(0.30, 7.75 - p["t"])))


def audit(rows):
    rows = [dict(r, centro=central(r)) for r in rows]
    out = {}
    for label, sub in [
        ("banda", [r for r in rows if band(r)]),
        ("fuera", [r for r in rows if (r["T"] and not band(r))]),
        ("total", rows),
    ]:
        out[label] = {}
        for k in ["478R", "486", "489T", "centro", "490"]:
            d = compare(sub, k)
            diff = Counter()
            details = []
            for r in sub:
                a = mark(r, r["478R"])
                b = mark(r, r[k])
                if a["point"] and b["point"]:
                    change = b["error"] - a["error"]
                    diff[
                        "mejor"
                        if change < -1e-6
                        else "peor"
                        if change > 1e-6
                        else "igual"
                    ] += 1
                if (
                    a["hit"] != b["hit"]
                    or a["wrong"] != b["wrong"]
                    or a["fp"] != b["fp"]
                    or a["correctLong"] != b["correctLong"]
                ):
                    details.append(
                        dict(
                            key=r["key"],
                            time=r["T"],
                            code=r["crf"],
                            base=r["478R"],
                            value=r[k],
                            newFP=bool(b["fp"] > a["fp"]),
                            newWrong=bool(b["wrong"] > a["wrong"]),
                        )
                    )
            out[label][k] = dict(summary=d, paired=dict(diff), changes=details)
    return out


if __name__ == "__main__":
    data = audit(
        list(map(json.loads, (HERE / "Evaluacion490.jsonl").read_text().splitlines()))
    )
    (HERE / "Especificidad490.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    for label, methods in data.items():
        for k, d in methods.items():
            m = d["summary"]
            print(label, k, m["point"], m["hit"], round(m["mae"] or 0, 3), d["paired"])
