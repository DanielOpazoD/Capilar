"""Obtener observaciones sin consultar ni clase, ni T90, ni pareja."""

from concurrent.futures import ProcessPoolExecutor
import hashlib, json, time
import numpy as np
from pathlib import Path

HOME = Path(__file__).resolve().parents[2] / "build" / "r82"
from previo80 import sense

SETS = {"ajuste": 3680001, "prueba": 3690001, "testigo": 3691001}


def process(task):
    path, digest = task
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    out = HOME / "raw" / (path.stem + ".npz")
    if out.is_file():
        with np.load(out) as d:
            assert d["digest"].item() == digest
        return
    row, x = sense(path)
    e = row["event"]
    tmp = out.with_suffix(".tmp.npz")
    np.savez(
        tmp,
        digest=digest,
        x=x if x is not None else np.empty(0),
        start=row["seg"]["start"] if x is not None else -1,
        event=[e[k] for k in ("t90", "onset", "at")] if e else [],
    )
    tmp.replace(out)


def main():
    (HOME / "raw").mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        pending = []
        for g, base in SETS.items():
            seen = set()
            n = 90 if g == "ajuste" else 60
            while len(seen) < n:
                for s in range(base, base + n):
                    f = HOME / g / (str(s) + ".json")
                    if s in seen or not f.is_file():
                        continue
                    records = json.loads(f.read_text())
                    assert len(records) == 10
                    for r in records:
                        pending.append(
                            pool.submit(
                                process,
                                (HOME / g / "clips" / (r["key"] + ".mp4"), r["sha"]),
                            )
                        )
                    seen.add(s)
                    if len(seen) % 10 == 0:
                        print(g, len(seen), flush=True)
                if pending and pending[0].done():
                    pending[0].result()
                time.sleep(2)
            for p in pending:
                p.result()
            print(g, len(pending), flush=True)


if __name__ == "__main__":
    main()
