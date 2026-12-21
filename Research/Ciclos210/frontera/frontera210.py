"""Un único render RGB alimenta tres codificadores H.264 en paralelo."""

import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import banco69
import frontera204 as base

ROOT = Path(__file__).resolve().parents[3] / "build/ciclos210"
SEEDS = range(11600001, 11600065)
GROUPS = {"frontera": None, "fina": 17, "fuerte": 35}


def init():
    base.ROOT = ROOT / "frontera"
    base.FOLDER = base.ROOT / "reto"
    base.SEEDS = SEEDS
    base.init()


def triple(cmd, *, stdin):
    """Conservar las opciones originales de banco69 y una sola entrada RGB24."""
    assert cmd[0] == "ffmpeg" and cmd.count("-i") == 1 and "rgb24" in cmd
    src = Path(cmd[-1])
    assert src.parent == base.FOLDER / "clips"
    output = cmd[cmd.index("pipe:0") + 1 :]
    assert output[0] == "-an" and "libx264" in output and "zerolatency" in output
    result = cmd.copy()
    for group, crf in GROUPS.items():
        if crf is not None:
            stream = output.copy()
            stream[stream.index("-crf") + 1] = str(crf)
            stream[-1] = str(ROOT / group / "reto/clips" / src.name)
            result.extend(stream)
    result.extend(
        [
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            str(base.ROOT / "rgb" / (src.stem + ".sha256")),
        ]
    )
    return subprocess.Popen(result, stdin=stdin)


def render(seed):
    with patch.object(
        banco69, "subprocess", SimpleNamespace(Popen=triple, PIPE=subprocess.PIPE)
    ):
        base.work(seed)
    return seed


def manifests():
    rows = [
        r for s in SEEDS for r in base.core.read(ROOT / "frontera/reto" / f"{s}.json")
    ]
    assert len(rows) == len({r["key"] for r in rows}) == 256
    for group, crf in GROUPS.items():
        current = []
        for r in rows:
            file = ROOT / group / "reto/clips" / (r["key"] + ".mp4")
            sha = base.core.digest(file)
            label, digest = (
                (ROOT / "frontera/rgb" / (r["key"] + ".sha256"))
                .read_text()
                .strip()
                .split("=")
            )
            assert label == "SHA256" and len(bytes.fromhex(digest)) == 32
            if crf is None or crf == r["crf"]:
                assert sha == r["sha"]
            current.append(dict(r, sha=sha, crf=crf or r["crf"], rgbSHA=digest))
        base.core.atomic(ROOT / group / "Manifiesto.json", current)
        yield (
            group,
            [ROOT / group / "reto/clips" / (r["key"] + ".mp4") for r in current],
        )


def register(path):
    import preparar_extra

    preparar_extra.WORK = path.parents[2]
    preparar_extra.process(path)
    return path.stem


def run(workers):
    if not __debug__ or not 1 <= workers <= 4:
        raise ValueError("Usar entre 1 y 4 procesos sin -O")
    timer = time.monotonic()
    for group in GROUPS:
        for sub in ("reto/clips", "registro"):
            (ROOT / group / sub).mkdir(exist_ok=True, parents=True)
    (ROOT / "frontera/rgb").mkdir(exist_ok=True)
    with ProcessPoolExecutor(workers, initializer=init) as pool:
        tasks = [pool.submit(render, s) for s in SEEDS]
        try:
            for n, t in enumerate(as_completed(tasks), 1):
                print(
                    "escena",
                    n,
                    t.result(),
                    round(time.monotonic() - timer, 1),
                    flush=True,
                )
        except BaseException:
            for t in tasks:
                t.cancel()
            raise
        for group, paths in list(manifests()):
            if group == "fina":
                from compartir210 import share

                print("perfiles compartidos", share(), flush=True)
            for n, key in enumerate(pool.map(register, paths), 1):
                if n % 8 == 0:
                    print(group, n, key, round(time.monotonic() - timer, 1), flush=True)


if __name__ == "__main__":
    run(int(os.getenv("WORKERS", "4")))
