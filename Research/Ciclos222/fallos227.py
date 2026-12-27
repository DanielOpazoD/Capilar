"""Diagnóstico posterior al examen. Los pares nunca se presentan al lector juntos."""

from rutas222 import T, ROOT, read, write
from metricas227 import compare, report
from sello226 import verify, digest
import numpy as np
from concurrent.futures import ProcessPoolExecutor


def replay(args):
    from lector226 import analyze

    path, r = args
    q = analyze(path)
    for k in ["214", "220", "226"]:
        assert bool(r[k]) == bool(q[k])
        if q[k]:
            assert abs(q[k]["t90"] - r[k]["t90"]) < 0.001
    return r["key"]


def run():
    verify()
    table = {}
    for name in ["173", "deriva", "estres"]:
        for row in read(ROOT / f"N{name}.json"):
            table[row["key"]] = row
    manifest = {}
    for name, part in [
        ("173", "prueba"),
        ("173", "testigo"),
        ("deriva", "reto"),
        ("estres", "reto"),
    ]:
        folder = T / "banco" / name / part
        for file in sorted(folder.glob("*.json")):
            if file.stem.isdigit():
                for z in read(file):
                    manifest[z["key"]] = (z, folder / "clips" / (z["key"] + ".mp4"))
    assert len(table) == len(manifest) == 1920 and table.keys() == manifest.keys()
    jobs = {}

    def describe(key):
        v, path = manifest[key]
        r = table[key]
        assert digest(path) == v["sha"]
        jobs[key] = (path, r)
        return dict(
            key=key,
            mode=v["mode"],
            law=v["law"],
            condition=v["condition"],
            arm=v.get("arm90"),
            camera=v["camera81"],
            simulated=r["T"],
            limit=1 - v["ceiling"] if v["case"] == "parada" else None,
            results={k: r[k]["t90"] if r[k] else None for k in ["214", "220", "226"]},
            probability=(1 - np.array(r["forecast"])[:, 38]).tolist()
            if "forecast" in r
            else None,
            checks=r.get("checks226"),
            route=r["route226"],
        )

    cases = []
    for key, r in table.items():
        e, fp = compare(r, "226")
        if fp or e >= 1:
            v = manifest[key][0]
            pair = v.get("paired82")
            cases.append(
                dict(
                    false=bool(fp),
                    case=describe(key),
                    paired=describe(pair) if pair else None,
                    clean=describe(v["clean82"]) if v.get("clean82") else None,
                )
            )
    groups = {}
    for k in ["pausa", "giro", "ambos", "otros"]:
        rows = []
        for key, r in table.items():
            v = manifest[key][0]
            a = v["law"] == "pausa"
            b = v["condition"] == "giro"
            if {"pausa": a, "giro": b, "ambos": a and b, "otros": not (a and b)}[k]:
                rows.append(r)
        groups[k] = report(rows, "226")
    with ProcessPoolExecutor(2) as pool:
        checked = list(pool.map(replay, jobs.values()))
    assert set(checked) == set(jobs)
    result = dict(cases=cases, groups=groups, replayed=checked)
    write(ROOT / "Fallos.json", result)
    print(len(checked), groups["ambos"])


if __name__ == "__main__":
    run()
