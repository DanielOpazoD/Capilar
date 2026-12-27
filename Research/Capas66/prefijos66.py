"""Cortar el render al emitir, rehacer el H.264 y repetir el lector sin completar el video."""

import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch

import cv2 as cv
import motor65
import numpy as np
from banco63 import decide, pool_init, read, visit

from banco66 import series
from capas66 import ROOT, save, scene, sha


class Enough(Exception):
    pass


def render_until(folder, h, r, count):
    class Stream:
        def __init__(self, *args, **kwargs):
            self.proc = subprocess.Popen(*args, **kwargs)
            self.stdin = self
            self.n = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.proc.stdin.close()
            assert self.proc.wait() == 0 and self.n == count

        def write(self, b):
            self.proc.stdin.write(b)
            self.n += 1
            if self.n == count:
                raise Enough

    shim = SimpleNamespace(Popen=Stream, PIPE=subprocess.PIPE)
    with patch.object(motor65, "subprocess", shim):
        try:
            motor65.render(folder, h, r, h, refine=True)
        except Enough:
            return
    raise AssertionError("El emisor solicitó más imágenes de las disponibles")


def identical(a, b, count):
    x = cv.VideoCapture(str(a))
    y = cv.VideoCapture(str(b))
    n = 0
    try:
        for i in range(count):
            ok, v = x.read()
            ok2, u = y.read()
            assert ok and ok2
            if not np.array_equal(v, u):
                n += 1
        assert not y.grab()
        return n
    finally:
        x.release()
        y.release()


def work(item):
    name, r, e = item
    cfg, h = scene(r["seed"], r["condition"])
    if name == "estable":
        cfg.update(
            move=0.35 * cfg["move"],
            tilt=0.25 * cfg["tilt"],
            roll51=0.0,
            zoom51=0.0,
            depth62=0.25 * cfg["depth62"],
            shine62=0.0,
        )
    z = next(z for kind, _, z, _, _ in series(name, r["seed"]) if kind == r["case"])
    rec = dict(
        cfg, key=r["key"], law61=r["law"], virtual=z, goal=r["T"], limit61=0.105, contact65=r["shadow"]
    )
    stop = e["at"] if e else r["start"] + 7.5
    n = int(np.floor(stop * r["fps"] + 1.0e-6)) + 1
    dest = ROOT / "prefijos/clips"
    render_until(dest, h, rec, n)
    path = dest / (r["key"] + ".mp4")
    delta = identical(ROOT / name / "clips" / path.name, path, n)
    legacy, details = decide(*visit(path), "60")
    obs, why = read(path)
    entry = dict(
        key=r["key"],
        sha=sha(path),
        base={k: float(legacy[k]) for k in ("onset", "at", "t90")} if legacy else None,
        why=details["why"],
        reason=why,
        changedFrames=delta,
        n=n,
        seed=r["seed"],
    )
    values = None
    if obs:
        entry.update(onset=float(obs["onset"]), at=float(obs["at"]))
        values = {k: obs[k] for k in ("x", "q", "support", "rest", "z", "zr", "qr")}
    return entry, values


def main():
    import sys

    negative = "--sin-cifra" in sys.argv
    cases = []
    for name in ("ajuste", "estable"):
        r = json.loads((ROOT / (name + ".json")).read_text())
        b = json.loads((ROOT / (name + "-base.json")).read_text())
        cases.extend((name, x, e["event"]) for x, e in zip(r, b, strict=True))
    rng = np.random.default_rng(66696)
    rng.shuffle(cases)
    cases = [v for v in cases if (v[2] is None) == negative][: (48 if negative else 200)]
    folder = ROOT / "prefijos"
    (folder / "clips").mkdir(parents=True, exist_ok=True)
    data = []
    obs = []
    with ProcessPoolExecutor(8, initializer=pool_init) as p:
        for j, (d, x) in enumerate(p.map(work, cases)):
            data.append(d)
            if x:
                obs.append(dict(index=j, **x))
    data_file = "prefijos" + ("-sin" if negative else "")
    save(ROOT / (data_file + ".json"), data)
    if obs:
        np.savez(ROOT / "prefijos-vid.npz", **{k: np.stack([v[k] for v in obs]) for k in obs[0]})
        import leer65

        with patch.object(leer65, "ROOT", ROOT):
            assert not negative, "Se esperaba ventana incompleta al truncar en 7,5 s"
            rows, events, *_ = leer65.decode_bank("prefijos")
    else:
        assert all(r["reason"] != "ok" for r in data)
        rows, events = data, [r["base"] for r in data]
    errors = []
    for j, ((name, r, e), a) in enumerate(zip(cases, events, strict=True)):
        if (e is None) != (a is None) or (
            e is not None and max(abs(e[k] - a[k]) for k in ("t90", "at", "onset")) > 0.001
        ):
            errors.append(
                dict(
                    seed=r["seed"],
                    case=r["case"],
                    full=e["t90"] if e else None,
                    prefix=float(a["t90"]) if a else None,
                )
            )
    result = dict(
        clips=len(rows),
        emissions=sum(bool(c[2]) for c in cases),
        differentClips=sum(r["changedFrames"] > 0 for r in rows),
        changedFrames=sum(r["changedFrames"] for r in rows),
        frames=sum(r["n"] for r in rows),
        changes=errors,
    )
    save(ROOT / ("Abstenciones.json" if negative else "Prefijos.json"), result)
    print(result)


if __name__ == "__main__":
    main()
