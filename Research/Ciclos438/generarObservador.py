"""Piloto visual offline. Solo material sintético histórico, sin salidas de modelos."""

import base64
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/ciclos432/banco"


def order(row):
    return hashlib.sha256(("441:piloto:" + row["key"]).encode()).digest()


def sample():
    pool = []
    for n in [*range(31007001, 31007025), *range(31008001, 31008025)]:
        pool.extend(json.loads((ROOT / f"meta/{n}.json").read_text()))
    assert len(pool) == 960
    selected = []
    used = set()
    for band in range(3):
        for j in range(4):
            target = "detenida" if j == 3 else "llega"
            quality = (18, 28)[(band + j) % 2]
            family = ("hill", "doble")[(band + j // 2) % 2]
            candidates = [
                r
                for r in pool
                if r["seed"] not in used
                and r["band"] == band
                and r["case"] == target
                and r["crf"] == quality
                and r["family"] == family
            ]
            row = min(candidates, key=order)
            used.add(row["seed"])
            selected.append(row)
    assert len(used) == 12
    clips = []
    for r in sorted(selected, key=lambda a: hashlib.sha256(order(a)).digest()):
        data = (ROOT / "clips" / (r["key"] + ".mp4")).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["sha"]
        meta = {k: r[k] for k in ("key", "T", "case", "start", "limit")}
        meta["src"] = "data:video/mp4;base64," + base64.b64encode(data).decode("ascii")
        clips.append(meta)
    return clips


if __name__ == "__main__":
    clips = sample()
    layout = (HERE / "observador441.html.in").read_text()
    (HERE / "Observador.html").write_text(
        layout.replace(
            "__CLIPS__", json.dumps(clips, allow_nan=False, separators=(",", ":"))
        )
    )
