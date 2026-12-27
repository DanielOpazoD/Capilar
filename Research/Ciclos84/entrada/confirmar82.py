"""Réplica del detector congelado en una película de cada mano de prueba y testigo de 82."""

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from diagnostico import decode, diagnose, trackers
from recortes82 import public_examples, summarize, windows

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "r82"
FROZEN = {
    "diagnostico.py": "bbfe78ae3ba1b2ebbbb2b02b32f867c0cdeccb9344311b058f4f684da906f25d",
    "recortes82.py": "6429831ae5f0e375c372fdcd3d9d3731c352239ac2a27371b29188d708a7f0f3",
}
CUTS = ("breve360", "soloEntrada", "conEntradaHasta045")
CANDIDATES = ("anterior78", "flujo", "visibilidad", "conjunto", "primerPasoConjunto")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan():
    if any(sha(HERE / k) != digest for k, digest in FROZEN.items()):
        raise ValueError("Se modificó la versión del piloto")
    seen = {seed for _, seed, _, _ in public_examples()}
    tasks = []
    for arm in ["prueba", "testigo"]:
        source = json.loads((ROOT / (arm + ".json")).read_text())
        by_hand = defaultdict(dict)
        for r in source:
            by_hand[r["seed"]][r["index82"]] = r
        assert len(source) == 600 and len(by_hand) == 60
        for i, seed in enumerate(sorted(by_hand)):
            records = by_hand[seed]
            assert sorted(records) == list(range(10))
            slot = i % 10
            r = records[slot]
            path = ROOT / arm / "clips" / (r["key"] + ".mp4")
            assert (
                path.is_file()
                and path.resolve().parent == (ROOT / arm / "clips").resolve()
            )
            tasks.append(
                (
                    path,
                    r["sha"],
                    float(r["start"]),
                    dict(
                        mano=seed,
                        arm=arm,
                        glove=bool(r["glove"]),
                        camera=r["camera81"],
                        slot=slot,
                        repetida=seed in seen,
                    ),
                )
            )
    assert len({m["mano"] for *_, m in tasks}) == 120
    assert sum(m["repetida"] for *_, m in tasks) == 4
    assert len({s for _, s, *_ in tasks}) == 120
    assert len({m["glove"] for *_, m in tasks}) == 2
    return tasks


def one(task):
    path, digest, truth, metadata = task
    if sha(path) != digest:
        raise ValueError("Película alterada")
    t, x = decode(path)
    out = {}
    for name, u, y, ref in windows(t, x, truth):
        if name not in CUTS:
            continue
        # El lector trabaja solo con los cuadros y sus tiempos locales.
        result = diagnose(u, y)
        c = result["candidatosMovimientoS"]
        assert set(c) == set(CANDIDATES)
        out[name] = dict(**metadata, ref=ref, lector=result["lector"]["motivo"], **c)
    assert set(out) == set(CUTS)
    return out


def interval(a, n):
    """Intervalo descriptivo bilateral de Wilson al 95 %, una ventana por mano."""
    if not n:
        return None
    z = 1.95996398454
    p = a / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    e = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / d
    return [max(0.0, m - e), min(1.0, m + e)]


def summarize_group(rows):
    n = len(rows)
    assert len({r["mano"] for r in rows}) == n
    out = {"n": n, "motivos": dict(Counter(r["lector"] for r in rows))}

    def correct(r, method):
        if r["ref"] is None:
            return r[method] is None
        return r[method] is not None and abs(r[method] - r["ref"]) < 0.1

    for k in CANDIDATES:
        s = summarize(rows, k)
        if rows[0]["ref"] is None:
            s["ic95TasaFalsos"] = interval(s["falsosDeMovimiento"], n)
        else:
            s["ic95TasaDentro100ms"] = interval(s["dentro100ms"], n)
        out[k] = s
    for other in ("anterior78", "visibilidad", "flujo"):
        binary = [(correct(r, other), correct(r, "conjunto")) for r in rows]
        gain = sum(b and not a for a, b in binary)
        loss = sum(a and not b for a, b in binary)
        out["conjuntoVs" + other] = dict(
            ganadas=gain, perdidas=loss, delta=(gain - loss) / n
        )
    return out


def report(sets):
    out = {}
    for cut in CUTS:
        rows = [r[cut] for r in sets]
        keep = [r for r in rows if not r["repetida"]]
        assert len(keep) == 116
        out[cut] = {
            "confirmacion": summarize_group(keep),
            "omitidas": len(rows) - len(keep),
        }
        for key in ("arm", "glove", "camera", "slot"):
            out[cut][key] = {
                str(g).lower(): summarize_group([r for r in keep if r[key] == g])
                for g in sorted({r[key] for r in keep})
            }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--procesos", type=int, default=4, choices=range(1, 6))
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O para verificar la integridad")
    tasks = plan()
    with ProcessPoolExecutor(args.procesos, initializer=trackers) as pool:
        results = list(pool.map(one, tasks, chunksize=1))
    out = dict(
        version=FROZEN,
        manosProcesadas=len(tasks),
        semillasOmitidas=sorted(t[-1]["mano"] for t in tasks if t[-1]["repetida"]),
        porCorte=report(results),
    )
    print(json.dumps(out, ensure_ascii=False, allow_nan=False, indent=1))


if __name__ == "__main__":
    main()
