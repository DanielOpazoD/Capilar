"""La vía de concordancia.py en lotes para el mismo examen. Requiere cargar el entorno del banco."""

import sys
from concurrent.futures import ProcessPoolExecutor
from consenso234 import OUT, SEEDS, digest, ROOT
import explorar168 as e

e.CACHE = OUT


def run(k):
    import preparar as p

    for name, value in p.read(ROOT / "SelloExtra.json").items():
        assert (
            digest(ROOT / ("consenso234.py" if name == "concordancia.py" else name))
            == value
        )
    p.one_thread()
    p.W = OUT
    subset = {"173": {"prueba": SEEDS[:32]}, "estres": {"reto": SEEDS[32:]}}[k]
    p.ARMS[k] = subset
    home = OUT / k
    rows = [
        r
        for name, group in subset.items()
        for i in group
        for r in p.read(home / name / f"{i}.json")
    ]
    assert len(rows) == len({r["key"] for r in rows}) == 32 * p.SIZES[k]
    for row in rows:
        path = next(home.glob("*/clips/" + row["key"] + ".mp4"))
        assert digest(path) == row["sha"]
    p.write(home / "ready.json", {"videos": len(rows)})
    pending = [v for v in e.jobs() if v[0] == k]
    if pending:
        with ProcessPoolExecutor(4) as pool:
            assert sum(pool.map(e.test, pending)) == len(pending)
    assert len(list((OUT / "bordes" / k).glob("*.json"))) == len(rows)

    def check_extra(key):
        assert key == k and p.read(home / "ready.json") == {"videos": len(rows)}
        assert {f.stem for f in (home / "raw").glob("*.npz")} == {
            r["key"] for r in rows
        }
        assert {f.stem for f in (OUT / "bordes" / k).glob("*.json")} == {
            r["key"] for r in rows
        }
        for row in rows:
            assert (
                digest(next(home.glob("*/clips/" + row["key"] + ".mp4"))) == row["sha"]
            )

    p.seal = check_extra
    p.prepare(k)


if __name__ == "__main__":
    run(sys.argv[1])
