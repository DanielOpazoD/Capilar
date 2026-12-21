"""Diagnóstico posterior. Comparar la fecha sugerida con la divergencia de imágenes."""

import json
from verificar173 import ROOT, OUT, read, score


def write_info():
    dest = OUT / "Divergencia.json"
    if dest.exists():
        return
    rows = read("LecturasEstres.json")
    data = {}
    for seed in sorted({r["seed"] for r in rows}):
        path = ROOT.parents[1] / f"build/ciclos168/estres/audit/{seed}.json"
        data[str(seed)] = json.loads(path.read_text())["firstDifference"]["perfusion"]
    assert len(data) == 96 and all(len(v) == 4 for v in data.values())
    dest.write_text(json.dumps(data, indent=1) + "\n")


def run():
    write_info()
    first = read("Divergencia.json")
    data = read("LecturasEstres.json")
    rr = {(r["seed"], r["slot"]): r for r in data}
    assert len(rr) == 768

    def units(r):
        return first[str(r["seed"])][r["slot"] // 2] / 30

    pairs = [(r, rr[s, i + 1]) for (s, i), r in rr.items() if i % 2 == 0]
    assert len(pairs) == 384 and all(a["T"] and not b["T"] for a, b in pairs)

    def compare(method):
        dates = []
        for r, c in pairs:
            a = r[method]
            b = c[method]
            valid = score(r, a)["valid"]
            dt = units(r) - r["start"]
            record = dict(
                seed=r["seed"],
                slot=r["slot"],
                divergence=dt,
                T=r["T"],
                prediction=a["t90"] if valid else None,
                premature=valid and a["t90"] <= r["T"] - 0.5,
                inPrefix=valid and a["t90"] + a["onset"] < units(r),
                control=b["t90"] if b else None,
                hit=score(r, a)["hit"],
            )
            dates.append(record)
        return dict(
            total=sum(t["prediction"] is not None for t in dates),
            beforeDividing=sum(t["inPrefix"] for t in dates),
            earlyByHalf=sum(t["premature"] for t in dates),
            earlyInPrefix=sum(t["premature"] and t["inPrefix"] for t in dates),
            both=sum(
                t["prediction"] is not None and t["control"] is not None for t in dates
            ),
            false=sum(t["control"] is not None for t in dates),
            incidents=[t for t in dates if t["premature"] or t["control"] is not None],
        )

    result = {k: compare(k) for k in ("last", "prior154", "prior166", "event")}
    (OUT / "Prefijo.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )
    for k in result:
        print(k, {i: j for i, j in result[k].items() if i != "incidents"})


if __name__ == "__main__":
    run()
