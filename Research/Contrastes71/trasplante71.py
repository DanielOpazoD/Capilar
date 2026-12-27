"""Pulso de la misma mano sobre controles. Diagnóstico posterior, sin reajuste de la regla."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256

import numpy as np
from banco63 import pool_init
from banco68 import Shade
from banco69 import paint
from capas66 import save
from lector70 import Lector70
from reposo69 import decode

from banco71 import HERE, ROOT, TEST, fields, series
from inferir71 import load, predict
from lotes71 import archive, read
from paquete71 import sensors
from politica71 import checked, decide
from textura71 import extract


@lru_cache
def reader():
    return Lector70(), load(), checked()


def test(job):
    name, seed, j = job
    items = list(series(name, seed))
    donor = items[j][0]
    assert donor["mode"] == "rebote"
    folder = ROOT / "pulso"
    actor, models, cfg = reader()
    results = []
    for index in (j + 1, 4, 5):
        r, h, _, _ = items[index]
        if not hasattr(h, "baseMaps"):
            h.baseMaps = {}
        key = sha256((donor["key"] + "-" + r["key"]).encode()).hexdigest()[:24]
        camera = Shade(r, h)
        camera.refine = True
        status = {}

        def altered(h, r, t):
            y, ix, w, d, goal = fields(h, r, t)
            assert goal is None
            u = np.maximum(0.0, t - donor["virtual"]) / donor["duration"]
            pulse = donor["flare"] * u**2 * np.exp(2 * (1 - u))
            # Un pulso aditivo independiente de la perfusión que se superpone al color aparente.
            status["admissible"] = r["case"] == "nulo" or bool(np.min((d - pulse)[t >= 0]) > 0.10)
            return y - pulse[:, None], ix, w, d - pulse, goal

        paint(h, dict(r, key=key), folder, camera, altered)
        path = folder / (key + ".mp4")
        obs = actor.observar(*decode(path))
        rec = dict(
            key=key,
            original=r["key"],
            donor=donor["key"],
            seed=seed,
            group=name,
            kind=r["case"],
            eligible=status["admissible"],
            base=bool(obs["event"]),
            votes=None,
            proposal=False,
            extra=False,
        )
        if "obs" in obs:
            native = extract(path, obs["seg"], obs["points"])
            inp = obs["obs"]
            q = predict(models, sensors(native[None], inp["clean"], inp["vis"]))[0]
            event, _ = decide(obs["vote"], obs["signal"], q, cfg)
            rec.update(
                votes=[int(v > 0) for v in q["z"]],
                proposal=bool(event),
                extra=bool(event and not obs["event"]),
            )
        results.append(rec)
    return results


def summarize(vals):
    z = np.array([v["votes"] for v in vals if v["votes"] is not None], int).reshape(-1, 3)
    return dict(
        n=len(vals),
        hands=len({v["seed"] for v in vals}),
        readable=len(z),
        controls=len({v["original"] for v in vals}),
        types=dict(Counter(v["kind"] for v in vals)),
        rawVotes=z.sum(0).tolist(),
        allThree=int((z.sum(1) == 3).sum()),
        past=sum(r["base"] for r in vals),
        trial=sum(r["proposal"] for r in vals),
        extra=sum(r["extra"] for r in vals),
        keys=[r["key"] for r in vals if r["extra"]],
    )


def main():
    cfg = checked()
    jobs = []
    before = {}
    for name in TEST:
        original = read(archive(name))
        for i, r in enumerate(read(ROOT / (name + ".json"))):
            if r["mode"] == "rebote":
                jobs.append((name, r["seed"], i % 6))
            p = original[i]
            q = p["trial"]
            before[r["key"]] = dict(
                votes=[int(v > 0) for v in q["z"]] if q else None,
                proposal=bool(decide(p["reference"], p["signal"], q, cfg)[0]),
            )
    (ROOT / "pulso").mkdir(exist_ok=True)
    with ProcessPoolExecutor(10, initializer=pool_init) as pool:
        rows = []
        for i, values in enumerate(pool.map(test, jobs)):
            rows.extend(values)
            if i % 24 == 23:
                print(i + 1, flush=True)
    assert len({v["key"] for v in rows}) == len(rows) == 3 * len(jobs)
    for r in rows:
        r["prior"] = before[r["original"]]
    save(ROOT / "variantes-pulso.json", rows)
    good = [v for v in rows if v["eligible"]]
    out = dict(
        donors=len(jobs),
        negative=summarize(good),
        ambiguous=summarize([v for v in rows if not v["eligible"]]),
        unalteredVotes=np.array([v["prior"]["votes"] for v in good if v["prior"]["votes"]])
        .sum(0)
        .tolist(),
        unalteredProposals=sum(v["prior"]["proposal"] for v in good),
    )
    save(HERE / "Trasplante.json", out)
    print(out)


if __name__ == "__main__":
    main()
