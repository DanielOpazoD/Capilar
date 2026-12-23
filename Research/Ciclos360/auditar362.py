"""Comprobar separación, prefijos y cambios aislados antes de puntuar."""

import csv
import json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import auditar344
import auditar354
from preparar355 import ready

from banco360 import HERE, SETS, B


def check(seed):
    auditar354.B = B
    auditar344.B = B
    file = B / "meta" / f"{seed}.json"
    ready(file)
    if seed in SETS["examen"] or seed in SETS["replica"]:
        return auditar354.audit(seed)
    rows = json.loads(file.read_text())
    factor = seed in SETS["factor"]
    assert len(rows) == (32 if factor else 2)
    assert len({r["raw"] for r in rows}) == (4 if factor else 2)
    assert len({r["T"] for r in rows}) == 2
    assert len({r["glove"] for r in rows}) == len({r["start"] for r in rows}) == 1
    variants = defaultdict(set)
    feeds = defaultdict(set)
    pref = defaultdict(set)
    for r in rows:
        assert r["seed"] == seed
        if r["T"]:
            assert r["T"] >= 6
        else:
            assert min(r["latent"]) > 0.1
        pref[r["crf"]].add(auditar344.check(r))
        feeds[r["family"], r["case"], r["light"], r["motion"]].add(r["feed"])
        variants[r["family"], r["case"]].add((r["crf"], r["light"], r["motion"]))
    assert all(len(x) == 1 for x in feeds.values())
    assert all(len(x) == 1 for x in pref.values())
    if factor:
        assert len(variants) == 4
        assert all(
            v == set(product([18, 28], ["estable", "descenso"], [0, 1]))
            for v in variants.values()
        )
    else:
        assert len(variants) == 2 and len(feeds) == 2
        assert all(r["light"] == "descenso" for r in rows)
    return set.union(*pref.values()), rows


def main():
    prior = set()
    hashes = set()
    for name in (
        "Examen",
        "Replica",
        "Control",
        "Transferencia",
        "Regresion",
        "Adicional",
    ):
        with (HERE.parent / "Ciclos354" / (name + "358R.csv")).open() as f:
            for r in csv.DictReader(f):
                prior.add(int(r["seed"]))
                hashes.add(r["sha"])
    seen = set()
    files = defaultdict(list)
    result = {}
    with ProcessPoolExecutor(2) as pool:
        for tag, seeds in SETS.items():
            assert prior.isdisjoint(seeds)
            prior.update(seeds)
            allrows = []
            for p, rows in pool.map(check, seeds):
                assert seen.isdisjoint(p)
                seen |= p
                for r in rows:
                    assert r["sha"] not in hashes
                    files[r["sha"]].append(r)
                allrows.extend(rows)
            result[tag] = {
                "hands": len(seeds),
                "videos": len(allrows),
                "controls": sum(r["T"] is None for r in allrows),
                "family": dict(Counter(r["family"] for r in allrows)),
                "crf": dict(Counter(r["crf"] for r in allrows)),
            }
            print(tag, len(allrows), flush=True)
    dup = []
    for k, g in files.items():
        if len(g) > 1:
            assert len({r["seed"] for r in g}) == 1
            assert (
                len({(B / "clips" / (r["key"] + ".mp4")).read_bytes() for r in g}) == 1
            )
            dup.append(
                {
                    "sha": k,
                    "keys": [r["key"] for r in g],
                    "distinctFeed": len({r["feed"] for r in g}),
                }
            )
    total = sum(v["videos"] for v in result.values())
    assert total == 1644
    result.update(count=total, distinct=len(files), duplicates=dup)
    (HERE / "Auditoria362.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
