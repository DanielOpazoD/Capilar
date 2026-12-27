"""Repetir los negativos con la implementación de 69B y revisar las particiones."""

from unittest.mock import patch

from banco68 import ROOT as OLD
from capas66 import save

import lector69
import retos69
from banco69 import HERE, ROOT, SETS
from banco_lectura69 import read
from confirmar69 import FRESH, guard
from lector_b69 import LectorB69
from muestras69 import HISTORY


def check():
    guard()
    hands = set()
    clips = set()
    series = {**SETS, **FRESH, **{"h-" + k: None for k in HISTORY}}
    for name, group in series.items():
        path = OLD if name.startswith("h-") else ROOT
        meta = read(path / (name.removeprefix("h-") + ".json"))
        seeds = set(r["seed"] for r in meta)
        assert not hands & seeds
        assert group is None or seeds == set(group)
        hands.update(seeds)
        for r in meta:
            assert r["sha"] not in clips
            clips.add(r["sha"])
    for seed in retos69.EXTRA:
        assert seed not in hands
        hands.add(seed)
        for r in read(ROOT / f"suaves/{seed}.json"):
            assert r["sha"] not in clips
            clips.add(r["sha"])
    print("Semillas y videos únicos", len(hands), len(clips), flush=True)

    def report(path, stats):
        assert sum(v["n"] for v in stats.values()) == 352
        assert not sum(v["fp"] for v in stats.values())
        assert path.name == "Retos.json"
        save(HERE / "RetosB.json", dict(uniqueSeeds=len(hands), uniqueClips=len(clips), negative=stats))

    with patch.object(lector69, "Lector69", LectorB69), patch.object(retos69, "save", report):
        retos69.run()


if __name__ == "__main__":
    check()
