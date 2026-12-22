"""Auditar selección, falsas certezas y relojes internos sin alterar umbrales."""

import json
from collections import Counter

import numpy as np

from informe329 import FORMATS, ROOT, compare, datasets


def inspect(rows):
    latent = [r for r in rows if r["p"] is not None and r["clock"] > 0]
    active = [r for r in latent if r["T"] is not None]
    controls = [r for r in latent if r["T"] is None]
    omitted = [r for r in rows if r["T"] is not None and not r["244"]]
    extra = [r for r in rows if r["route"] == "adicional"]
    out = {
        "n": len(rows),
        "profiles": len(latent),
        "positive": len(active),
        "controls": len(controls),
        "omitted": len(omitted),
        "routes": dict(Counter(r["route"] for r in omitted)),
        "additional": len(extra),
        "correctAdditional": sum(int(compare(r, "328")[0] < 0.5) for r in extra),
        "falseAdditional": sum(int(compare(r, "328")[1]) for r in extra),
    }
    for k in ("baseline", "direct", "end", "guard", "clock"):
        e = np.array([r[k] - r["T"] for r in active])
        out[k] = {
            "mae": float(abs(e).mean()),
            "bias": float(e.mean()),
            "hit": int((abs(e) < 0.5).sum()),
        }
    for k, cut in (("p", 0.94), ("lateP", 0.82), ("cross", 0.98)):
        out[k] = {
            "cut": cut,
            "positive": sum(r[k] >= cut for r in active),
            "controls": sum(r[k] >= cut for r in controls),
            "brier": float(
                np.mean([(r[k] - float(r["T"] is not None)) ** 2 for r in latent])
            ),
        }
    return out


if __name__ == "__main__":
    data, history = datasets()
    groups = {name: data[name] for name in ("examen", "frontera")}
    groups.update({f: [r for r in data["codec"] if r["format"] == f] for f in FORMATS})
    groups["archive"] = history
    result = {k: inspect(rows) for k, rows in groups.items()}
    for k, v in result.items():
        print(
            k,
            v["positive"],
            v["routes"],
            v["cross"],
            v["additional"],
            v["correctAdditional"],
            v["falseAdditional"],
        )
    (ROOT / "Confianza329.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
