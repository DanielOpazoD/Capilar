"""Diagnóstico de iluminación pareado, ejecutado después de la evaluación principal."""

import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

import serie342

from banco348 import HERE, B
from inversa352 import TARGET, compare
from lector352 import verify
from puntuacion352 import read


def setup():
    serie342.B = TARGET
    serie342.init()


def extract(item):
    serie342.process(("base", item))
    serie342.process(("fotos", item))


def main():
    import torch

    from forma349 import inputs
    from politica351 import configuration, decision, eligible, integrate, supported
    from red350 import ensemble

    verify()
    torch.set_num_threads(1)
    rr = list(compare())
    with ProcessPoolExecutor(10, initializer=setup) as pool:
        jobs = [
            pool.submit(extract, (TARGET / "clips" / (r["key"] + ".mp4"), r["sha"]))
            for r in rr
        ]
        for i, f in enumerate(as_completed(jobs), 1):
            f.result()
            if i % 14 == 0:
                print(i, flush=True)

    z = inputs(rr, TARGET / "fotos")
    obs = integrate(z, ensemble(z, False))
    cfg = configuration()
    old = {r["key"]: r for r in read("Replica352.csv") if r["light"] == "inversa"}
    out = []
    for r, m in zip(rr, obs, strict=True):
        b = old[r["key"]]
        data = []
        for src, a in [(B, b), (TARGET, r)]:
            ref = json.loads((src / "base" / (r["key"] + ".json")).read_text())
            assert ref["sha"] == a["sha"]
            data.append(ref)
        row = {
            k: r[k]
            for k in (
                "key",
                "seed",
                "raw",
                "case",
                "crf",
                "T",
                "start",
                "limit",
                "contrast",
            )
        }
        row.update(
            sha=r["sha"],
            shaOriginal=b["sha"],
            route=data[1]["route"],
            routeOriginal=data[0]["route"],
            supportOriginal=b["supported"],
            validOriginal=b["valid"],
            eligibleOriginal=b["eligible"],
            clockOriginal=b["net_t"],
            evidenceOriginal=b["evidence"],
        )
        assert not b["base_t"] and not b["amplio_t"]
        tick = data[1]["base"]
        base = (
            {"t": tick["t90"], "at": tick["at"], "side": data[1]["side"]}
            if tick
            else None
        )
        choices, _, q = decision(base, m, cfg)
        row.update(
            supported=supported(m),
            eligible=eligible(m),
            valid=bool(m["valid"]),
            clock=m["t"] if m["valid"] else None,
            evidence=q if m["valid"] else None,
        )
        for name, v in choices.items():
            for k in ("t", "at", "side"):
                row[name + "_" + k] = (v or {}).get(k)
        out.append(row)
    verify()
    with (HERE / "SinRampa352.csv").open("w", newline="") as file:
        wr = csv.DictWriter(file, fieldnames=list(out[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(out)
    print(Counter(r["route"] for r in out), Counter(r["routeOriginal"] for r in out))


if __name__ == "__main__":
    main()
