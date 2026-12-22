"""Prueba secundaria posterior al examen. Manos nuevas y política sin cambios."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parents[1] / "build/ciclos324/extra"
CLIPS = HOME / "reto/clips"
FIRST = 27500001


def init():
    import banco323 as b
    import sinperdida323 as loss

    import codec324 as c

    loss.init()
    b.ROOT = HOME.parent
    b.ARMS["extra"] = FIRST
    b.init("extra")
    c.HOME, c.CLIPS, c.FIRST, c.FORMATS = HOME, CLIPS, FIRST, ("mp4", "rgb")


def run(seed):
    from codec324 import work
    from lector328 import analyze

    f = HOME / (str(seed) + ".json")
    if f.exists():
        return seed
    assert work(seed) == seed
    rows = json.loads((HOME / "reto" / f.name).read_text())
    assert len(rows) == 4 and rows[0]["T"] == rows[2]["T"] and 7.5 <= rows[0]["T"] < 8.5
    result = []
    for r in rows:
        file = CLIPS / (r["key"] + ".mp4")
        assert sha256(file.read_bytes()).hexdigest() == r["sha"]
        z = analyze(file)
        m = {
            k: r[k]
            for k in (
                "seed",
                "key",
                "T",
                "start",
                "sourceKey",
                "format",
                "arm",
                "sha",
                "raw",
                "glove",
                "ceiling",
                "slot",
            )
        }
        result.append({**m, **{k: z[k] for k in ("244", "316", "328", "route")}})
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False))
    tmp.replace(f)
    return seed


def generate():
    import csv

    from sello328 import verify

    verify()
    sequence = range(FIRST, FIRST + 96)
    with (ROOT / "Tomas329.csv").open() as file:
        assert not set(sequence) & {int(r["seed"]) for r in csv.DictReader(file)}
    (HOME / "raw").mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(11, initializer=init) as pool:
        jobs = [pool.submit(run, s) for s in sequence]
        for i, t in enumerate(as_completed(jobs), 1):
            s = t.result()
            if i % 8 == 0 or i == 1:
                print(i, s, flush=True)
    verify()
    rows = [
        r for seed in sequence for r in json.loads((HOME / f"{seed}.json").read_text())
    ]
    (ROOT / "Extra329.json").write_text(
        json.dumps(rows, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    )


def report():
    from efecto329 import effect
    from informe329 import DATES, pack, read

    rows = read(ROOT / "Extra329.json")
    by = {}
    for r in rows:
        by.setdefault(r["sourceKey"], {})[r["format"]] = r
    assert len(rows) == len({r["key"] for r in rows}) == 384 and len(by) == 192
    assert all(len(p) == 2 and p["rgb"]["raw"] == p["mp4"]["raw"] for p in by.values())
    stats = {}
    for f in ("mp4", "rgb"):
        group = [r for r in rows if r["format"] == f]
        assert sum((r["T"] or 0) >= 8 for r in group) == 48
        stats[f] = pack(group)
        for k in DATES:
            late = [r[k] for r in group if (r["T"] or 0) >= 8 and r[k]]
            stats[f][k]["from8"] = len(late)
            stats[f][k]["below8"] = sum(e["t90"] < 8 for e in late)
        print(
            f,
            [
                (
                    k,
                    stats[f][k]["valid"],
                    stats[f][k]["hit"],
                    stats[f][k]["fp"],
                    stats[f][k]["mae"],
                )
                for k in DATES
            ],
        )
    stats["paired"] = {k: effect(by, k, "mp4", "rgb") for k in DATES}
    (ROOT / "Frontera329.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate()
    report()
