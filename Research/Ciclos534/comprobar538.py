"""Lectura desde fotogramas originales de cada positivo, sin ocultar discordancias."""

import json
from rutas538 import HERE
from extraer536 import root
from sensor534 import read
from malla535 import sample
from inferir537 import predict
from lector538 import single, limits
from decision538 import decide


def replay():
    out = []
    for i, r in enumerate(json.loads((HERE / "Decisiones538.json").read_text())):
        for k, v in r["reads"].items():
            if v["sensible"] is None and v["538"] is None:
                continue
            b = root(r["seed"])
            rows = json.loads((b / f"meta/{r['seed']}.json").read_text())
            start = next(z["start"] for z in rows if z["key"] == r["key"])
            lo = round((start - r["pre"]) * 30)
            hi = round((start + (r["post"] if k == "corto" else float(k))) * 30)
            a, m = sample(*read(b / "clips" / (r["key"] + ".mp4"), lo, hi))
            p = single(a, m, predict(a[None])[0])
            result = decide(p, limits())
            for method in ["538", "sensible"]:
                if v[method] is None:
                    assert result[method] is None
                else:
                    assert abs(result[method] - v[method]) < 0.0001
            out.append(
                dict(
                    index=i,
                    window=k,
                    t=r["T"],
                    strict=result["538"],
                    sensitive=result["sensible"],
                    score=result["score"],
                )
            )
    (HERE / "Paridad538.json").write_text(json.dumps(out, indent=2) + "\n")
    print("Reproducciones", len(out))


if __name__ == "__main__":
    replay()
