"""Seguir la decisión del falso compartido sin cambiar el lector sellado."""

from comparar203 import read, ROOT, KEYS, compare
import json


def load_source(key):
    import numpy as np

    folder = ROOT.parents[1] / "build/ciclos198/banco/173"
    records = {r["key"]: r for r in read(folder / "prueba.json")}
    control = records[key]
    pair = records[control["paired82"]]
    with np.load(folder / "referencia.npz") as f:
        curves = [
            f["d"][f["keys"].tolist().index(r["key"])].tolist() for r in [control, pair]
        ]
    assert abs(curves[0][-1] - control["ceiling"]) < 1e-6
    return dict(
        ceiling=control["ceiling"],
        shape=control["law"],
        glove=control["glove"],
        fingers=control["fingers"],
        fork=control["fork"],
        first=control["firstDifference82"],
        fps=control["fps"],
        curves=curves,
        pair=pair["key"],
    )


def inspect():
    summary = read(ROOT / "Resultado.json")["sets"]["total"]
    rows = read(ROOT / "Lecturas.json")
    rule = read(ROOT / "Politica.json")["rule"]
    (key,) = summary["202"]["false"]
    assert all(summary[k]["false"] == [key] for k in KEYS)
    dest = ROOT / "Caso.json"
    source = read(dest)["source"] if dest.exists() else load_source(key)
    control = next(r for r in rows if r["key"] == key)
    good = next(r for r in rows if r["key"] == source["pair"])
    assert control["T"] is None and good["T"] is not None
    assert control["route202"] == "compartida"
    assert (
        control["score202"][0] < rule["cross"] and control["score202"][2] > rule["veto"]
    )
    assert min(source["curves"][0]) > 0.10

    def decision(r):
        return dict(
            key=r["key"],
            truth=r["T"],
            start=r["start"],
            estimate=r["202"]["t90"],
            when=r["202"]["at"] - r["start"],
            score=r["score202"],
        )

    # Solo contabilidad. La política de 202 permanece intacta.
    inherited = [r for r in rows if r["202"] and r["190"]]
    below = [r for r in inherited if r["score202"][0] <= rule["cross"]]
    result = dict(
        source=source,
        control=decision(control),
        paired=decision(good),
        cutoffNew=rule["cross"],
        veto=rule["veto"],
        inherited=len(inherited),
        below=len(below),
        belowHits=sum(compare(r, "202")[0] < 0.5 for r in below),
        belowFP=sum(compare(r, "202")[1] for r in below),
    )
    if dest.exists():
        assert read(dest) == result
    else:
        dest.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    print({k: v for k, v in result.items() if k != "source"})


if __name__ == "__main__":
    inspect()
