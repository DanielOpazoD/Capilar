"""Reconstruir en local las cuatro variantes CRF 14 de los dos pares con MP4 idéntico."""

import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from compresion269 import SIM, SRC, W, extract, g, get

DEST = W.parent / "recodificados"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def recode(seed, temp):
    bank = W / "estres"
    rows = get(bank / "reto" / f"{seed}.json")
    info = next(r for r in get(bank / "rgb269" / f"{seed}.json") if r["slot"] == 0)
    assert rows[0]["sha"] == rows[1]["sha"] and info["firstDecoded"] == info["frames"]
    states = list(g.base.series("reto", seed))
    r, hand, _, _ = states[0]
    SIM.material(hand, r)
    hand.baseMaps = {}
    files = []
    for i in (0, 1):
        assert digest(bank / "reto/clips" / (rows[i]["key"] + ".mp4")) == rows[i]["sha"]
        raw = temp / "input.rgb"
        with raw.open("wb") as stream:
            cmd = extract(stream, temp, states[i], g.base.paint, rows[i])
        cmd[cmd.index("-crf") + 1] = "14"
        clip = temp / f"{seed}-{i}.mp4"
        cmd[-1] = str(clip)
        with raw.open("rb") as stream:
            subprocess.run(cmd, stdin=stream, check=True)
        files.append(clip)
    first = SRC.check_prefix(*files, info["firstRGB"])
    assert first == info["firstByCRF"]["14"] and first <= info["t90Frame"]
    for clip in files:
        target = DEST / clip.name
        if target.exists():
            assert digest(clip) == digest(target)
        else:
            clip.rename(target)
        print(target.name, digest(target), "primer cambio", first, flush=True)


if __name__ == "__main__":
    assert (
        __debug__ and W == Path(__file__).resolve().parents[3] / "build/ciclos264/banco"
    )
    SIM.pool_init()
    g.setup()
    DEST.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=W) as folder:
        for seed in (19300005, 19300033):
            recode(seed, Path(folder))
