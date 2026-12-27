"""Post hoc. Repetir las 16 manos con deriva inversa, suprimiendo solo la ganancia añadida."""

import json
from concurrent.futures import ProcessPoolExecutor

import banco348 as sim

TARGET = sim.B / "sinrampa"


class Flat(sim.Camera):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert kwargs["kind"] == "inversa" and not self.local
        self.gain[:] = 1.0


def setup():
    sim.B = TARGET
    sim.Camera = Flat
    sim.init()


def original():
    return [r for r in sim.records("replica") if r["light"] == "inversa"]


def compare():
    rr = original()
    assert len(rr) == 112
    for a in rr:
        b = json.loads((TARGET / f"meta/{a['seed']}.json").read_text())[a["slot"]]
        assert a["sha"] != b["sha"]
        assert all(a[k] == b[k] for k in a if k != "sha")
        yield b


if __name__ == "__main__":
    for d in ["clips", "meta", "fotos", "base"]:
        (TARGET / d).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6, initializer=setup) as pool:
        seeds = sorted({r["seed"] for r in original()})
        for i, _ in enumerate(pool.map(sim.make, seeds)):
            print(i + 1, flush=True)
    assert len(list(compare())) == 112
