"""Comprobar la intervención sobre la luz antes de puntuar cualquier decisión."""

import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import auditar344
from banco348 import SETS as OLD

from banco354 import HERE, LIGHTS, SETS, B


def audit(seed):
    auditar344.B = B
    rows = json.loads((B / f"meta/{seed}.json").read_text())
    assert len(rows) == 16 and all(r["seed"] == seed for r in rows)
    for k in ("glove", "contrast", "start", "crf", "family", "band", "match"):
        assert len({r[k] for r in rows}) == 1
    assert abs(rows[0]["T"] - rows[4]["T"]) >= 0.7 - 1e-6
    assert len({r["raw"] for r in rows}) == 4
    assert len({r["feed"] for r in rows}) == 16
    pref = []
    for j in range(4):
        g = rows[4 * j : 4 * j + 4]
        assert [r["light"] for r in g] == list(LIGHTS)
        assert all(
            r["slot"] == j
            and r["raw"] == g[0]["raw"]
            and r["T"] == g[0]["T"]
            and r["latent"] == g[0]["latent"]
            for r in g
        )
        assert (g[0]["T"] is not None) == (j < 2)
        if j == 2:
            assert min(g[0]["latent"]) > 0.1
        if j == 3:
            assert max(g[0]["latent"]) == 0
        dig = [auditar344.check(r) for r in g]
        assert len(set(dig)) == 1, (seed, j)
        pref.extend(dig)
    assert len(set(pref[:12])) == 1
    return set(pref), rows


def main():
    ids = set().union(*OLD.values())
    keys = set()
    prefixes = set()
    hashes = set()
    stats = {}
    with ProcessPoolExecutor(2) as pool:
        for tag, seeds in SETS.items():
            assert ids.isdisjoint(seeds)
            ids.update(seeds)
            jobs = []
            for seed in seeds:
                for _ in range(3600):
                    if (B / f"meta/{seed}.json").is_file():
                        break
                    time.sleep(1)
                jobs.append(pool.submit(audit, seed))
            first = []
            duplicates = []
            for job in jobs:
                prefix, rows = job.result()
                assert prefixes.isdisjoint(prefix)
                prefixes.update(prefix)
                assert keys.isdisjoint(r["key"] for r in rows)
                keys.update(r["key"] for r in rows)
                dig = Counter(r["sha"] for r in rows)
                assert hashes.isdisjoint(dig)
                hashes.update(dig)
                duplicates.extend([s for s, n in dig.items() if n > 1])
                first.append(rows[0])
            stats[tag] = dict(
                hands=len(first),
                videos=16 * len(first),
                series=4 * len(first),
                duplicates=duplicates,
                **{
                    k: dict(Counter(str(r[k]) for r in first))
                    for k in ["family", "band", "glove", "crf"]
                },
            )
            print(tag, len(first), len(duplicates), flush=True)
    assert len(keys) == 1920
    for a in ("ajuste", "cal"):
        for b in ("examen", "replica"):
            assert not set(stats[a]["crf"]) & set(stats[b]["crf"])
    (HERE / "Auditoria354.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    main()
