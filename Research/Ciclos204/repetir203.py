"""Verificar el antiguo falso y su gemelo directamente en los dos archivos."""

import json
from comparar209 import read, ROOT


def main():
    from lector208 import analyze
    from rutas204 import V

    pair = read(ROOT / "Balance.json")["history"]
    out = {}
    for name in ["control", "paired"]:
        row = pair[name]
        path = V / "banco/173/prueba/clips" / (row["key"] + ".mp4")
        r = analyze(path)
        for k in ["202", "208"]:
            assert bool(r[k]) == bool(row[k])
            if row[k]:
                assert abs(r[k]["t90"] - row[k]["t90"]) < 0.001
        out[name] = dict(
            key=row["key"],
            prior=r["202"],
            new=r["208"],
            pAbsent=sum(z[38] for z in r["forecast"]) / 4,
            pNear=sum(z[41] for z in r["forecast"]) / 4,
            score=r["score208"],
        )
    (ROOT / "Repeticion203.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )
    print(out)


if __name__ == "__main__":
    main()
