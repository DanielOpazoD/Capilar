"""Comparar el anclaje antes del primer píxel distinto en el reto histórico de la campaña 149."""

from auditar188 import CACHE, BUILD
from pathlib import Path
import numpy as np
import json


def main():
    bank = BUILD / "ciclos144" / "estres"
    rows = json.loads((bank / "registros.json").read_text())
    with np.load(CACHE / "149interpolado.npz") as a, np.load(CACHE / "149.npz") as b:
        assert a["keys"].tolist() == b["keys"].tolist() == [r["key"] for r in rows]
        x = np.stack([a["x"], b["x"]])
    results = []
    for i in range(0, 768, 2):
        r, s = rows[i : i + 2]
        assert r["seed"] == s["seed"] and r["slot"] + 1 == s["slot"]
        if r["onset"] != s["onset"]:
            continue
        audit = json.loads((bank / "audit" / f"{r['seed']}.json").read_text())
        frame = audit["firstDifference"]["perfusion"][r["slot"] // 2]
        close = r["onset"] + 0.625 + 0.125 * np.arange(75)
        observed = (x[:, i] != x[:, i + 1]).any(2)
        premature = observed & (close <= frame / 30 + 1e-8)
        results.append(
            [
                premature[0, ::2].any(),
                premature[0, 1::2].any(),
                premature[1, 1::2].any(),
            ]
        )
    inherited, mixed, earlier = np.array(results).T
    return dict(
        pairs=384,
        aligned=len(results),
        priorDifferencesOriginal=int(inherited.sum()),
        priorDifferencesInterpolated=int(mixed.sum()),
        priorDifferencesPreceding=int(earlier.sum()),
        removed=int((mixed & ~earlier).sum()),
        added=int((~mixed & earlier).sum()),
    )


if __name__ == "__main__":
    info = main()
    f = Path(__file__).with_name("Comparacion149.json")
    if f.exists():
        assert info == json.loads(f.read_text())
    else:
        f.write_text(json.dumps(info, indent=2) + "\n")
    print(info)
