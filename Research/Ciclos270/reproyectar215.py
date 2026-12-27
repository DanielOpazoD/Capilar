"""Volver a codificar la misma entrada RGB del simulador sin tocar los bancos del examen."""

from pathlib import Path
import subprocess, json, hashlib
from compresion269 import SIM, SRC, extract, g

root = Path(__file__).resolve().parents[2] / "build"
home = root / "ciclos270" / "repeticion215"
home.mkdir(exist_ok=True)
SIM.pool_init()
SRC.SETS = {
    k: range(11300001 + i * 100, 11300049 + i * 100)
    for i, k in enumerate(["prueba", "testigo"])
}
g.setup()
rows = json.loads((root / "ciclos210/banco/173/testigo/11300102.json").read_text())
states = list(SRC.series("testigo", 11300102))
r, h, _, _ = states[0]
SIM.material(h, r)
h.baseMaps = {}
outputs = []
for i in [2, 3, 8, 9]:
    raw = home / f"{i}.rgb"
    with raw.open("wb") as f:
        cmd = extract(f, home, states[i], SRC.render, rows[i])
    for q in [14, 18, 23, 27, 31]:
        clip = home / f"{i}-{q}.mp4"
        args = cmd.copy()
        args[args.index("-crf") + 1] = str(q)
        args[-1] = str(clip)
        with raw.open("rb") as f:
            subprocess.run(args, stdin=f, check=True)
        digest = hashlib.sha256(clip.read_bytes()).hexdigest()
        if q == 27:
            assert digest == rows[i]["sha"]
        outputs.append(
            dict(
                slot=i, crf=q, key=rows[i]["key"], sha=digest, bytes=clip.stat().st_size
            )
        )
    raw.unlink()
    print(i, flush=True)
(home / "recodificacion.json").write_text(json.dumps(outputs))
