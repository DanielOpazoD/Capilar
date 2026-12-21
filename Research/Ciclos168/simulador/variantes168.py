"""Ampliar la disjunción de manifiestos a las recodificaciones de las series 126, 144, 150, 156 y 162."""

from hashlib import sha256
from pathlib import Path
import argparse
import json
from time import sleep

from sets168 import C


def read(path):
    return json.loads(path.read_text())


def variants():
    earlier = C.parent / "ciclos126"
    inputs = {r["key"]: r for r in read(earlier / "estres" / "reto.json")}
    keys, seeds, hashes = set(), set(), set()
    for label in ("original", "crf18", "crf12", "crf0", "rgb0"):
        folder = earlier / "compresion" / label
        rows = read(folder / "reto.json")
        assert len(rows) == 10
        for r in rows:
            source = inputs[r["key"]]
            assert r["seed"] == source["seed"]
            assert (label == "original") == (r["sha"] == source["sha"])
            path = folder / "clips" / (r["key"] + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == r["sha"]
            keys.add(r["key"])
            seeds.add(r["seed"])
            hashes.add(r["sha"])
    assert (len(keys), len(seeds), len(hashes)) == (10, 5, 50)
    recent = read(Path(__file__).resolve().parents[2] / "Ciclos144/reto/Compresion.json")
    seeds.add(recent["seed"])
    keys.update(recent["keys"])
    base = C.parent / "ciclos144" / "compresion" / str(recent["seed"])
    for variant, spec in recent["variants"].items():
        for name, digest in zip(recent["keys"], spec["hashes"], strict=True):
            path = base / variant / (name + ".mp4")
            assert sha256(path.read_bytes()).hexdigest() == digest
            hashes.add(digest)
    assert (len(keys), len(seeds), len(hashes)) == (12, 6, 55)
    checked = 0
    for cycle, start, variants in (
        (150, 7300001, {"crf27", "crf18", "hevc10", "rgb0"}),
        (156, 7700001, {"crf27", "rgb0"}),
        (162, 8000001, {"crf27", "rgb0"}),
    ):
        prior = C.parent / f"ciclos{cycle}"
        inputs = {r["key"]: r for r in read(prior / "estres" / "reto.json")}
        base = prior / "codec"
        for seed in range(start, start + 96):
            pair = read(base / f"{seed}.json")
            assert pair["seed"] == seed and len(pair["keys"]) == 2
            assert set(pair["variants"]) == variants
            for label, spec in pair["variants"].items():
                for key, row in zip(pair["keys"], spec["details"], strict=True):
                    assert inputs[key]["seed"] == seed
                    if label == "crf27":
                        assert row["sha"] == inputs[key]["sha"]
                    else:
                        path = base / label / (key + ".mp4")
                        assert sha256(path.read_bytes()).hexdigest() == row["sha"]
                        checked += 1
                    keys.add(key)
                    seeds.add(seed)
                    hashes.add(row["sha"])
    assert (len(keys), len(seeds), checked) == (588, 294, 960)
    lossless = read(Path(__file__).resolve().parents[2] / "Ciclos162/reto/ParesRGB.json")
    pair = lossless["reference"]
    assert pair["seed"] == 8000076 and pair["slots"] == [0, 1]
    for key, copy in zip(pair["keys"], lossless["losslessRGB"], strict=True):
        assert inputs[key]["seed"] == pair["seed"] and inputs[key]["sha"] == pair["sha"]
        path = C.parent / "ciclos162" / "gemelos" / copy["filename"]
        assert sha256(path.read_bytes()).hexdigest() == copy["sha"]
        keys.add(key)
        seeds.add(pair["seed"])
        hashes.add(copy["sha"])
    assert (len(keys), len(seeds)) == (590, 294)
    return keys, seeds, hashes


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()
    keys, seeds, hashes = variants()
    print(len(keys), len(seeds), len(hashes), flush=True)
    counts = {}
    for bank in ("deriva", "173", "estres"):
        folder = C / bank
        while args.wait and not (folder / "ready.json").exists():
            sleep(5)
        arms = ("prueba", "testigo") if bank == "173" else ("reto",)
        rows = [r for arm in arms for r in read(folder / (arm + ".json"))]
        assert keys.isdisjoint(r["key"] for r in rows)
        assert seeds.isdisjoint(r["seed"] for r in rows)
        assert hashes.isdisjoint(r["sha"] for r in rows)
        counts[bank] = len(rows)
    assert sum(counts.values()) == 1920
    result = dict(previousKeys=len(keys), previousSeeds=len(seeds),
                  previousHashes=len(hashes), additionalEncodings=1006,
                  videosChecked=counts, overlap=0)
    Path(__file__).with_name("Variantes.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
