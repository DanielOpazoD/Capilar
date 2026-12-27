"""Sextetos originales de 74 y pares que difieren solo en el rebote posterior a T90."""

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import banco74 as b
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "build" / "r80"
SETS = {"examen": range(3630001, 3630051), "replica": range(3631001, 3631051)}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check():
    seeds = set().union(*SETS.values())
    assert len(seeds) == 100
    for base in ROOT.parent.glob("r[0-9]*"):
        if base == ROOT:
            continue
        for name in ("examen", "replica", "entrena", "verifica"):
            for prefix in ("", "*/"):
                for f in base.glob(prefix + name + "/*.json"):
                    if f.stem.isdecimal():
                        assert int(f.stem) not in seeds, f
    for name in SETS:
        assert not (ROOT / name).exists() and not (ROOT / (name + ".json")).exists()


def alternate(r, seed, j):
    cfg = dict(r, key=sha256(f"80/{seed}/{j}/rebound".encode()).hexdigest()[:24])
    if r["mode"] == "rebote":
        cfg.update(mode="completa", duration=1.0, flare=0.0)
    else:
        assert r["mode"] == "completa"
        rng = np.random.default_rng([seed, j, 8042])
        cfg.update(
            mode="rebote",
            flare=float(rng.uniform(0.015, 0.125)),
            duration=float(rng.uniform(0.42, 2.5)),
        )
    return cfg


def series(name, seed):
    extras = []
    for j, (r, h, stage, amp) in enumerate(b.series(name, seed)):
        yield r, h, stage, amp
        if r["goal"] is None or r["mode"] not in ("completa", "rebote"):
            continue
        alt = alternate(r, seed, j)
        t = np.arange(-round(r["start"] * 30), 301) / 30
        base = b.sim.fields(h, r, t)[0]
        other = b.sim.fields(h, alt, t)[0]
        keep = t <= r["goal"]
        assert np.array_equal(base[keep], other[keep])
        assert np.any(base[~keep] != other[~keep])
        extras.append((alt, h, stage, amp))
    assert j == 5
    yield from extras


def same_prefix(a, b, n):
    ca, cb = cv.VideoCapture(str(a)), cv.VideoCapture(str(b))
    try:
        for k in range(n):
            oka, x = ca.read()
            okb, y = cb.read()
            assert oka and okb and np.array_equal(x, y), (a, b, k)
    finally:
        ca.release()
        cb.release()


def check_pair(folder, orig, alt):
    assert alt["paired"] == orig["key"]
    assert {orig["mode"], alt["mode"]} == {"completa", "rebote"}
    assert all(
        orig[k] == alt[k]
        for k in orig
        if k not in ("key", "sha", "mode", "flare", "duration")
    )
    n = round(orig["start"] * 30) + int(np.floor(orig["T"] * 30)) + 1
    same_prefix(
        folder / "clips" / (orig["key"] + ".mp4"),
        folder / "clips" / (alt["key"] + ".mp4"),
        n,
    )


def render(pair):
    arm, seed = pair
    folder = ROOT / arm
    b.sim.ROOT = ROOT
    b.sim.series = series
    b.sim.work(pair)
    file = folder / f"{seed}.json"
    rows = json.loads(file.read_text())
    targets = [
        r
        for r in rows[:6]
        if r["T"] is not None and r["mode"] in ("completa", "rebote")
    ]
    assert len(rows) == 6 + len(targets)
    for orig, alt in zip(targets, rows[6:], strict=True):
        alt["paired"] = orig["key"]
        check_pair(folder, orig, alt)
    for row in rows:
        assert digest(folder / "clips" / (row["key"] + ".mp4")) == row["sha"]
    b.sim.save(file, rows)
    return seed


def main():
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    check()
    tic = time.monotonic()
    for name in SETS:
        (ROOT / name / "clips").mkdir(parents=True)
    print("Semillas disjuntas", flush=True)
    keys = set()
    hashes = set()
    with ProcessPoolExecutor(max_workers=4, initializer=b.sim.pool_init) as pool:
        for name, seeds in SETS.items():
            for i, seed in enumerate(pool.map(render, [(name, s) for s in seeds]), 1):
                if i % 5 == 0:
                    print(name, i, round(time.monotonic() - tic, 1), flush=True)
            blocks = [
                json.loads((ROOT / name / f"{s}.json").read_text()) for s in seeds
            ]
            rows = [r for z in blocks for r in z[:6]]
            assert len(rows) == 300
            rows.extend(r for z in blocks for r in z[6:])
            for row in rows:
                assert row["key"] not in keys and row["sha"] not in hashes
                keys.add(row["key"])
                hashes.add(row["sha"])
            b.sim.save(ROOT / (name + ".json"), rows)
            print(name, len(rows), round(time.monotonic() - tic, 1), flush=True)
    print("Finalizado", len(keys), flush=True)


def audit():
    """Verifica manifiestos ya generados y busca duplicaciones con vídeos previos."""
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    keys, hashes = set(), set()
    for arm, seeds in SETS.items():
        folder = ROOT / arm
        rows = json.loads((ROOT / f"{arm}.json").read_text())
        originals, variants = rows[:300], rows[300:]
        assert [r["seed"] for r in originals] == [s for s in seeds for _ in range(6)]
        assert not any("paired" in r for r in originals)
        targets = [
            r
            for r in originals
            if r["T"] is not None and r["mode"] in ("completa", "rebote")
        ]
        assert [r["key"] for r in targets] == [r["paired"] for r in variants]
        for orig, alt in zip(targets, variants, strict=True):
            check_pair(folder, orig, alt)
        for r in rows:
            assert r["sha"] == digest(folder / "clips" / (r["key"] + ".mp4"))
            assert r["sha"] not in hashes and r["key"] not in keys
            keys.add(r["key"])
            hashes.add(r["sha"])
        print(
            arm, len(originals), "originales y", len(variants), "variantes", flush=True
        )
    prior_seeds, prior_hashes = set(), set()
    for number in range(74, 80):
        for path in (ROOT.parent / f"r{number}").glob("**/clips"):
            if path.parent.name not in ("examen", "replica", "entrena", "verifica"):
                continue
            for file in path.parent.glob("[0-9]*.json"):
                if not file.stem.isdecimal():
                    continue
                for r in json.loads(file.read_text()):
                    assert r["key"] not in keys and r["sha"] not in hashes, file
                    prior_hashes.add(r["sha"])
                    prior_seeds.add(r["seed"])
    assert prior_seeds.isdisjoint(set().union(*SETS.values()))
    print(
        len(keys),
        "vídeos nuevos sin duplicados con",
        len(prior_hashes),
        "SHA-256 previos de",
        len(prior_seeds),
        "semillas",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--auditar", action="store_true", help="Comprobar los vídeos ya generados"
    )
    if parser.parse_args().auditar:
        audit()
    else:
        main()
