"""Verdad de terreno a 30 Hz desde el inicio real de la retirada hasta los 10 s."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np
from reconstruir168 import deny_reader_files

if __name__ == "__main__":
    sys.addaudithook(deny_reader_files)

import cierreDeriva168
import luz168

OUT = luz168.OUT.parent / "trayectorias"
SECONDS = np.arange(301, dtype=float) / 30
BANKS = ("deriva", "173", "estres")
LEVELS = (90, 95, 99, 100)


def first_frame(recovery, level):
    """Primer cuadro observado en que se alcanza el nivel. NaN si no ocurrió."""
    assert recovery.ndim == 2 and recovery.shape[1] == len(SECONDS)
    reached = recovery >= level / 100 - 1e-10
    return np.where(reached.any(axis=1), SECONDS[reached.argmax(axis=1)], np.nan)


def labels(deficit, has_blanching, t90):
    assert deficit.shape == (len(t90), len(SECONDS))
    assert has_blanching.shape == t90.shape
    assert np.isfinite(deficit).all()
    assert np.max(np.abs(deficit[~has_blanching]), initial=0) < 1e-7
    assert np.all(deficit[has_blanching, 0] > 0.1)
    recovery = np.where(has_blanching[:, None], 1.0 - deficit, np.nan)
    reached = {f"firstFrame{k}": first_frame(recovery, k) for k in LEVELS}
    crossed = np.isfinite(t90)
    assert np.array_equal(crossed, np.isfinite(reached["firstFrame90"]))
    lag = reached["firstFrame90"][crossed] - t90[crossed]
    assert np.all((-1e-7 <= lag) & (lag <= 1 / 30 + 1e-6))
    for a, b in zip(LEVELS[:-1], LEVELS[1:], strict=True):
        t = reached[f"firstFrame{a}"]
        u = reached[f"firstFrame{b}"]
        assert np.all(np.isnan(u) | (t <= u))
    return dict(
        seconds=SECONDS, deficit=deficit, recovery=recovery,
        hasBlanching=has_blanching, t90=t90, **reached
    )


def reconstruct(bank):
    source = cierreDeriva168 if bank == "deriva" else luz168
    _, arms = source.plan(bank)
    keys, cases, targets, deficits = [], [], [], []
    for arm, seeds in arms.items():
        for seed in seeds:
            states, rows = source.scene(bank, arm, seed)
            for (r, h, _, _), rec in zip(states, rows, strict=True):
                assert (r["key"], r["case"], r["start"]) == (
                    rec["key"], rec["case"], rec["start"]
                )
                frame0 = round(30 * r["start"])
                clock = np.arange(-frame0, 301) / 30
                _, _, _, d, target = luz168.src.sim.fields(h, r, clock)
                assert target == rec["T"] == r["goal"]
                keys.append(r["key"])
                cases.append(r["case"])
                targets.append(np.nan if target is None else target)
                deficits.append(d[frame0:])
    assert len(set(keys)) == len(keys)
    data = labels(np.stack(deficits), np.asarray(cases) != "nulo", np.asarray(targets))
    return dict(keys=np.asarray(keys), case=np.asarray(cases), **data)


def check_and_save(bank, data):
    q = np.stack([np.interp(luz168.GRID, SECONDS, y) for y in data["deficit"]])
    with np.load(luz168.OUT / (bank + ".npz"), allow_pickle=False) as truth:
        np.testing.assert_array_equal(data["keys"], truth["keys"])
        np.testing.assert_array_equal(q.astype("f"), truth["canonical"])
    path = OUT / (bank + ".npz")
    if not path.exists():
        tmp = path.with_suffix(".part.npz")
        np.savez(tmp, **data)
        tmp.replace(path)
    with np.load(path, allow_pickle=False) as saved:
        assert set(saved.files) == set(data)
        for name, v in data.items():
            np.testing.assert_array_equal(saved[name], v)
    recovery = data["recovery"]
    return dict(
        videos=len(data["keys"]),
        withBlanching=int(data["hasBlanching"].sum()),
        withT90=int(np.isfinite(data["t90"]).sum()),
        firstFrameCounts={
            str(k): int(np.isfinite(data[f"firstFrame{k}"]).sum()) for k in LEVELS
        },
        surpass100=int(np.any(recovery > 1.0 + 1e-10, axis=1).sum()),
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    opt = parser.parse_args()
    luz168.src.sim.pool_init()
    OUT.mkdir(exist_ok=True, parents=True)
    report = {}
    for bank in BANKS:
        path = luz168.OUT / (bank + ".npz")
        while opt.wait and not path.exists():
            time.sleep(3)
        report[bank] = check_and_save(bank, reconstruct(bank))
        print(bank, report[bank], flush=True)
    output = Path(__file__).with_name("Trayectorias.json")
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
