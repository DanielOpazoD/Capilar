"""Evaluar las esquinas en el examen completo, los gemelos positivos y el fallo con movimiento."""

from vigia287 import flag, monitor, measure, store, read, ROOT
from concurrent.futures import ProcessPoolExecutor
from metricas287 import compare
import sys


def test(r):
    from rutas282 import T, BUILD

    base = T if r["seed"] != 20300060 else BUILD / "ciclos270"
    (path,) = (base / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4")
    return dict(
        key=r["key"],
        original=monitor(
            path, r.get("origin") if r["seed"] != 20300060 else r["286"]["onset"]
        ),
    )


if __name__ == "__main__":
    original = sum(
        [read(ROOT / f"lecturas/P{k}.json") for k in ["173", "deriva", "estres"]], []
    )
    confirm = read(ROOT / "lecturas/Restres.json")
    seeds = {r["seed"] for r in read(ROOT / "Deriva287.json")}
    positive = [r for r in confirm if r["seed"] in seeds and r["T"]]
    (case,) = [
        r
        for r in read(ROOT / "lecturas/Lestres.json")
        if r["seed"] == 20300060 and r["slot"] == 5
    ]
    assert len(original) == 1920 and len(positive) == 48
    if "--generar" in sys.argv:
        with ProcessPoolExecutor(6) as pool:
            a = list(pool.map(test, original + [case], chunksize=8))
            b = list(
                pool.map(
                    measure,
                    [
                        (r, {"neutral": {"286": None}, "ramp": {"286": None}})
                        for r in positive
                    ],
                )
            )
        store("PruebaLuz287.json", a + b)
    table = {r["key"]: r for r in read(ROOT / "PruebaLuz287.json")}
    assert len(table) == 1969
    marked = [r for r in original if flag(table[r["key"]]["original"])]
    output = dict(
        original=len(original),
        missing=sum(table[r["key"]]["original"] is None for r in original),
        marked=len(marked),
        wouldVeto=sum(bool(r["286"]) for r in marked),
        hitsLost=sum(int(compare(r, "286")[0] < 0.5) for r in marked),
        sentinel=flag(table[case["key"]]["original"]),
    )
    for k in ["neutral", "ramp"]:
        output[k] = dict(
            n=len(positive),
            marked=sum(flag(table[r["key"]][k]) for r in positive),
            missing=sum(table[r["key"]][k] is None for r in positive),
        )
    store("Luz287.json", output)
    print(output)
