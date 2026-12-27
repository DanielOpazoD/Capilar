"""Relectura secundaria del subgrupo seleccionado por indistinguibilidad en píxeles."""

from concurrent.futures import ProcessPoolExecutor
from repetir131 import reader
from bancos126 import CACHE, ROOT, read, write
from verificar131 import score, stats


def analyze(row):
    mode, r = row
    path = CACHE / "compresion" / mode / "clips" / (r["key"] + ".mp4")
    got = reader().analyze(path)
    if mode == "original":
        assert bool(got["event"]) == bool(r["event"])
        if got["event"]:
            assert abs(got["event"]["t90"] - r["event"]["t90"]) < 1e-4
    return dict(
        seed=r["seed"],
        key=r["key"],
        T=r["T"],
        start=r["start"],
        event=got["event"],
        reason=got["reason"],
        base=got["anchor"],
        prev=got["prev"],
    )


if __name__ == "__main__":
    seeds = {d["seed"] for d in read(ROOT / "compresion/Comparacion.json")}
    rows = [
        r
        for r in read(ROOT / "r131/LecturasEstres.json")
        if r["seed"] in seeds and r["slot"] in (0, 1)
    ]
    assert len(rows) == 10
    data = {}
    with ProcessPoolExecutor(5) as pool:
        for mode in ["original", "crf18", "crf12", "crf0", "rgb0"]:
            rr = list(pool.map(analyze, [(mode, r) for r in rows]))
            data[mode] = dict(
                summary={m: stats(rr, m) for m in ["base", "prev", "event"]}, rows=rr
            )
            print(mode, data[mode]["summary"]["event"], flush=True)
    write(ROOT / "r131/Compresion.json", data)
