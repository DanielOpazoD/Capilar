"""Recupera los perfiles directos de los cuartetos de entrenamiento de 318, antes del codificador."""

import csv
import hashlib
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / "build"
DATA = BASE / "ciclos324/antes"
OLD = BASE / "ciclos318/rgb319"
SOURCE = ROOT.parent / "Ciclos318"


def sha(x):
    return hashlib.sha256(x).hexdigest()


def decode(job):
    import sinperdida323 as loss
    from comprimir319 import code

    seed, pairs = job
    target = DATA / f"{seed}.npz"
    if target.exists():
        return seed
    keys = [code(seed, i) for i in range(4)]
    by = {
        r[role]: r["raw" + role.title()] for r in pairs for role in ("event", "control")
    }
    assert set(keys) == set(by)
    data = subprocess.check_output(
        ["zstd", "-dq", "-c", str(OLD / "sinperdida" / f"{seed}.zst")]
    )
    rgb = np.frombuffer(data, dtype="u1").copy().reshape(4, -1)
    rgb[1:] += rgb[:1]
    samples = []
    with TemporaryDirectory(dir=DATA) as tmp:
        d = Path(tmp)
        loss.DEST = d
        for k in keys:
            image = rgb[list(by).index(k)]
            assert sha(image) == by[k]
            (d / (k + ".rgb")).write_bytes(image)
            (d / (k + ".mp4")).symlink_to(OLD / (k + ".mp4"))
            z = loss.extract(k)
            if z is not None:
                samples.append(z)
    array = np.stack(samples).astype("f") if len(samples) == 4 else np.empty(0, "f")
    assert np.isfinite(array).all()
    f = target.with_suffix(".tmp.npz")
    np.savez(f, x=array, seed=seed)
    f.replace(target)
    return seed


def main():
    from sinperdida323 import init

    DATA.mkdir(exist_ok=True, parents=True)
    with (SOURCE / "RGB319.csv").open() as f:
        rows = list(csv.DictReader(f))
    jobs = [
        (s, [r for r in rows if int(r["seed"]) == s])
        for s in range(27000001, 27000097)
        if s != 27000018
    ]
    with ProcessPoolExecutor(5, initializer=init) as pool:
        for i, seed in enumerate(pool.map(decode, jobs), 1):
            if i % 8 == 0 or i == 1:
                print(i, seed, flush=True)
    prior = json.loads((SOURCE / "nube/matrices.json").read_text())
    with np.load(BASE / "ciclos318/nube/banco318.npz", allow_pickle=False) as f:
        bank = dict(f)
    for key, x in bank.items():
        assert sha(x.tobytes()) == prior["hashes"][key]
    missing = []
    for name, seeds in (("entrena", jobs[:71]), ("verifica", jobs[71:])):
        keep = []
        extra = []
        for i, (s, pairs) in enumerate(seeds):
            with np.load(DATA / f"{s}.npz", allow_pickle=False) as f:
                x = f["x"]
            assert np.allclose([float(r["T"]) for r in pairs], bank[name + "_dates"][i])
            if not x.size:
                missing.append(s)
                continue
            keep.append(i)
            extra.append(x)
        bank[name + "_twin"] = np.concatenate(
            [bank[name + "_twin"][keep], np.stack(extra)], axis=3
        )
        bank[name + "_dates"] = bank[name + "_dates"][keep]
        prior["twins"][name] = len(keep)
    prior["source"] = sha(Path(__file__).read_bytes())
    prior["previous"] = prior["input"]
    prior["excluded"] += missing
    prior["hashes"] = {k: sha(x.tobytes()) for k, x in bank.items()}
    prior["shapes"] = {k: list(x.shape) for k, x in bank.items()}
    dest = DATA.parent / "nube/banco324.npz"
    with dest.open("xb") as f:
        np.savez_compressed(f, **bank)
    prior["input"] = sha(dest.read_bytes())
    (ROOT / "nube/matrices.json").write_text(json.dumps(prior, indent=2) + "\n")
    print(prior["twins"], missing, prior["input"])


if __name__ == "__main__":
    main()
