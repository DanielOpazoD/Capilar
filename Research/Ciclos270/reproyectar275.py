"""Únicamente diagnóstico posterior de la mano del falso positivo nuevo."""

from pathlib import Path
from compresion269 import SIM, SRC, extract, g, s
import subprocess, json, hashlib

home = Path(__file__).resolve().parents[2] / "build/ciclos270"
folder = home / "repeticion275"
folder.mkdir(exist_ok=True)
SIM.pool_init()
SRC.SETS = s.SETS["173"]
g.setup()
rows = json.loads((home / "banco/estres/reto/20300060.json").read_text())
states = list(g.base.series("reto", 20300060))
r, h, _, _ = states[0]
SIM.material(h, r)
h.baseMaps = {}
outputs = []
for i in [0, 1, 4, 5]:
    raw = folder / f"{i}.rgb"
    with raw.open("wb") as f:
        cmd = extract(f, folder, states[i], g.base.paint, rows[i])
    for q in [14, 23, 27]:
        clip = folder / f"{i}-{q}.mp4"
        args = cmd.copy()
        args[args.index("-crf") + 1] = str(q)
        args[-1] = str(clip)
        with raw.open("rb") as f:
            subprocess.run(args, stdin=f, check=True)
        digest = hashlib.sha256(clip.read_bytes()).hexdigest()
        if q == 23:
            assert digest == rows[i]["sha"]
        outputs.append(
            dict(
                slot=i, crf=q, key=rows[i]["key"], sha=digest, bytes=clip.stat().st_size
            )
        )
    raw.unlink()
    print(i, flush=True)
(folder / "recodificacion.json").write_text(json.dumps(outputs))
