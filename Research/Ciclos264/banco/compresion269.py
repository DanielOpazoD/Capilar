"""Cotejar píxeles RGB antes y después de codificar las parejas todavía idénticas al T90."""

import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import banco69
import numpy as np
from prefijos import get, write

from generar import W, d, g, s

EXTRA = W.parent / "confirmacion/banco"
SRC = d.src
SIM = SRC.sim
CRFS = (14, 27)


@contextmanager
def mirror(stream, call, args, **kwargs):
    """Guardar exactamente los bytes entregados al proceso original de FFmpeg."""
    assert not call and args[0] == "ffmpeg" and args[-1].endswith(".mp4")
    call.extend(args)
    with subprocess.Popen(args, **kwargs) as proc:
        send = proc.stdin.write

        def tee(data):
            n = send(data)
            assert n == len(data)
            stream.write(data)
            return n

        with patch.object(proc.stdin, "write", tee):
            yield proc


def extract(stream, temp, state, paint, row):
    r, h, _, _ = state
    assert r["key"] == row["key"] and r["goal"] == row["T"]
    camera = SIM.Shade(r, h)
    camera.refine = True
    cmd = []
    shim = SimpleNamespace(
        PIPE=subprocess.PIPE, Popen=lambda *a, **kw: mirror(stream, cmd, *a, **kw)
    )
    with patch.object(banco69, "subprocess", shim):
        meta = paint(h, r, temp, camera, SIM.fields)
    assert camera.n == 300 and meta["sha256"] == row["sha"]
    assert cmd[cmd.index("-crf") + 1] == str(row["crf"])
    return cmd


def raw_compare(left, right, framebytes, n, cut):
    first = n
    changed = 0
    for j in range(n):
        a, b = left.read(framebytes), right.read(framebytes)
        assert len(a) == len(b) == framebytes
        if a != b:
            first = min(first, j)
        if j == cut:
            mask = np.frombuffer(a, np.uint8) != np.frombuffer(b, np.uint8)
            changed = int(np.count_nonzero(mask.reshape(-1, 3).any(1)))
    assert not left.read(1) and not right.read(1)
    return first, changed


def render(folder, arm, seed, slot, rows, image):
    pair = rows[slot : slot + 2]
    a, b = pair
    assert a["seed"] == b["seed"] == seed and b["paired82"] == a["key"]
    assert image["files"] == [a["sha"], b["sha"]]
    n = round(30 * a["start"]) + 301
    cut = int(np.floor(30 * (a["start"] + a["T"]) + 1e-7))
    assert image["frame"] > cut
    if folder.name == "estres":
        source = g.base.series
        paint = g.base.paint
    else:
        source = d.series if folder.name == "deriva" else SRC.series
        paint = SRC.render
    states = list(source(arm, seed))
    r, h, _, _ = states[0]
    SIM.material(h, r)
    h.baseMaps = {}
    size = 3 * h.rest.shape[0] * h.rest.shape[1]
    with TemporaryDirectory(dir=W) as tmp:
        base = Path(tmp)
        commands = []
        raws = [base / f"{i}.rgb" for i in range(2)]
        for i, row in enumerate(pair):
            with raws[i].open("wb") as stream:
                commands.append(extract(stream, base, states[slot + i], paint, row))
        with raws[0].open("rb") as left, raws[1].open("rb") as right:
            first, changed = raw_compare(left, right, size, n, cut)
        assert b["fork"] <= first <= image["frame"] <= n
        assert commands[0][:-1] == commands[1][:-1]
        observed = {}
        for crf in CRFS:
            clips = []
            for raw, cmd in zip(raws, commands, strict=True):
                alt = cmd.copy()
                alt[alt.index("-crf") + 1] = str(crf)
                clips.append(Path(alt[-1]))
                if crf != a["crf"]:
                    alt[-1] = str(base / f"{raw.stem}-{crf}.mp4")
                    clips[-1] = Path(alt[-1])
                    with raw.open("rb") as stdin:
                        subprocess.run(alt, stdin=stdin, check=True)
            pixel = SRC.check_prefix(*clips, min(first, n - 1))
            assert first <= pixel <= n
            if crf == a["crf"]:
                assert pixel == image["frame"]
            observed[str(crf)] = pixel
    return {
        "seed": seed,
        "slot": slot,
        "hashes": image["files"],
        "crf": a["crf"],
        "frames": n,
        "t90Frame": cut,
        "firstRGB": first,
        "differentPixelsAtT90": changed,
        "firstDecoded": image["frame"],
        "firstByCRF": observed,
    }


def cohorts():
    return [(W / "173", arm, seeds, 2) for arm, seeds in s.SETS["173"].items()] + [
        (W / "deriva", "reto", d.SEEDS, 2),
        (W / "estres", "reto", range(19300001, 19300097), 4),
        (EXTRA / "estres", "reto", range(19400001, 19400049), 4),
    ]


def main():
    assert __debug__
    SIM.pool_init()
    SRC.SETS = s.SETS["173"]
    g.setup()
    todo = [
        (folder, arm, seeds, seed, n)
        for folder, arm, seeds, n in cohorts()
        for seed in seeds
    ]
    assert len(todo) == 288
    deadline = time.monotonic() + 7200
    while todo:
        assert time.monotonic() < deadline
        for task in todo.copy():
            folder, arm, seeds, seed, n = task
            file = folder / "pixeles" / f"{seed}.json"
            if not file.exists():
                continue
            out = folder / "rgb269" / file.name
            out.parent.mkdir(exist_ok=True)
            if not out.exists():
                rows = get(folder / arm / file.name)
                images = get(file)
                assert len(images) == n
                checks = []
                with patch.object(g, "SEEDS", seeds):
                    for i, image in enumerate(images):
                        r = rows[2 * i]
                        if image["frame"] / 30 - r["start"] > r["T"] + 1e-8:
                            checks.append(render(folder, arm, seed, 2 * i, rows, image))
                write(out, checks)
            todo.remove(task)
        print("Manos procesadas", 288 - len(todo), flush=True)
        if todo:
            time.sleep(8)


if __name__ == "__main__":
    main()
