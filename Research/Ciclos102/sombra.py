"""Contraste descriptivo con los cortes de desarrollo sin la suspensión global."""

import csv, json
from pathlib import Path
from verificar import score, audit, read

ROOT = Path(__file__).resolve().parent


def statistics():
    out = ROOT / "r107"
    results = {}
    for name, group in [("principal", ""), ("reto", "Reto"), ("deriva", "Deriva")]:
        rows = read(out / f"Lecturas{group}.json")
        with (out / f"Lectores-{name}.csv").open() as fd:
            table = list(csv.DictReader(fd))
        additions = []
        assert len(rows) == len(table)
        for r, x in zip(rows, table):
            assert x["clave"] == r["key"]
            value = x["106_sombra"]
            if r["base"]:
                assert float(value) == r["base"]["t90"]
            elif value:
                e = dict(t90=float(value), onset=r["onset"], at=r["onset"] + 9.9)
                r["event"] = e
                measure = score(r, e)
                additions.append(
                    dict(
                        key=r["key"],
                        seed=r["seed"],
                        slot=r["slot"],
                        T=r["T"],
                        t=e["t90"],
                        error=measure["error"],
                        hit=measure["hit"],
                        fp=measure["fp"],
                    )
                )
        expected = read(out / "Comparadores.json")[name]["106_sombra"]["all"]
        assert len(additions) == expected["valid"] + expected["fp"] - sum(
            r["base"] is not None for r in rows
        )
        results[name] = dict(
            hands=len({r["seed"] for r in additions}),
            hits=sum(r["hit"] for r in additions),
            added=additions,
        )
        if not group:
            z = audit(rows)
            results[name].update(
                gate=z["gate"],
                globalStats=z["global"]["all"],
                slow=z["global"]["slow"],
                pair=z["global"]["paired"]["total"],
            )
    return results


if __name__ == "__main__":
    path = ROOT / "r107/Sombra.json"
    data = statistics()
    if path.exists():
        assert data == read(path)
    else:
        path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    for g, d in data.items():
        print(
            g,
            d["hands"],
            d["hits"],
            [(v["slot"], round(v["T"], 2), round(v["error"], 3)) for v in d["added"]],
        )
    print(data["principal"]["gate"]["failed"])
    print(data["principal"]["globalStats"]["ciVs85"])
