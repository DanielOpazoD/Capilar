"""Preparar las observaciones a ciegas y repetir las decisiones exactas de 71."""

import sys
import time

import banco69
import banco71
import inferir69
import inferir70
import inferir71
import lotes71
import numpy as np
import politica71
import torch
from capas66 import save, sha
from historico71 import LEGACY as older
from historico71 import cache, eligible
from lotes71 import read
from paquete71 import sensors
from seleccion71 import DEV as train
from seleccion71 import SAFETY as safety

import inferir72
from banco72 import ROOT, SETS, TEST

DEV = tuple("71-" + k for k in train + safety) + ("seguridad", "estres")
LEGACY = tuple("71-" + k for k in (*banco71.TEST, *("prev-" + n for n in older)))
HOLD = TEST + ("reto",) + LEGACY


def fresh_inputs(name, ids):
    xs = []
    for seed in ids:
        with np.load(ROOT / "puntos" / name / f"{seed}.npz", allow_pickle=False) as f:
            xs.append({k: v[:, 0] for k, v in f.items()})
    obs = {k: np.concatenate([j[k] for j in xs]) for k in xs[0]}
    return sensors(obs.pop("native"), obs["clean"], obs["vis"]), obs


def raw(name):
    return ROOT / ("lectura-" + name + ".npz")


def prepare(name):
    """La tabla de entrada no transporta objetivo, parentesco ni el instante verdadero."""
    keys = []
    data = []
    if name.startswith("71-"):
        old = name[3:]
        if old.startswith("prev-"):
            with np.load(cache(old[5:]), allow_pickle=False) as f:
                direct = dict(zip(f["keys"], f["x"], strict=True))
        else:
            x, _ = lotes71.load_observations(old, banco71.SETS[old])
            direct = {p["key"]: a for p, a in zip(read(lotes71.archive(old)), x, strict=True)}
        for p in original(name):
            if eligible(p["reference"], p["signal"]):
                keys.append(p["key"])
                data.append(direct[p["key"]])
    elif name in ("estres", "reto"):
        paths = sorted((ROOT / name).glob("*.json"))
        assert len(paths) == (336 if name == "estres" else 1024)
        for path in paths:
            p = read(path)
            if p["trial"]:
                keys.append(p["key"])
                data.append(np.load(path.with_suffix(".npy"), allow_pickle=False))
    else:
        index = read(ROOT / "puntos" / name / "index.json")
        assert index["tests"] == ["nuevo"] and index["code"] == sha(banco69.HERE / "reposo69.py")
        a, b, c = inferir69.load(), inferir70.load(), inferir71.load()
        preds = []
        ids = SETS[name]
        for i in range(0, len(ids), 8):
            x, obs = fresh_inputs(name, ids[i : i + 8])
            for v, s, q, item in zip(
                inferir69.predict(a, obs),
                inferir70.predict(b, obs),
                inferir71.predict(c, x),
                x,
                strict=True,
            ):
                rec = index["rows"][len(preds)]
                if rec["nuevo"] != "ok":
                    v = s = q = None
                else:
                    v.update({k: rec[k] for k in ("start", "stable", "delta", "support")})
                preds.append(dict(key=rec["key"], state=rec["nuevo"], reference=v, signal=s, trial=q))
                if eligible(v, s):
                    keys.append(rec["key"])
                    data.append(item)
        assert len(preds) == 6 * len(ids)
        save(ROOT / (name + "-lectores.json"), preds)
    assert len(set(keys)) == len(data)
    np.savez(raw(name), keys=np.array(keys), x=np.asarray(data, dtype="e").reshape(-1, 38, 13, 24))
    print(name, len(keys), flush=True)


def original(name):
    # Sin las decisiones de 67, las etiquetas ni los registros de los hermanos.
    old = name[3:]
    if old.startswith("prev-"):
        import lotes70

        for _, _, p in lotes70.table(old[5:]):
            yield p
    else:
        yield from read(lotes71.archive(old))


def baseline(name):
    cfg = politica71.checked()
    if name in ("estres", "reto"):
        for path in sorted((ROOT / name).glob("*.json")):
            p = read(path)
            r = {k: p[k] for k in ("seed", "case", "key", "mode")}
            yield dict(r, T=None), p["old"], p
        return
    if name.startswith("71-"):
        gen = lotes71.table(name[3:])
    else:
        c69, c70 = lotes71.rule69(), lotes71.rule70()
        labels = read(ROOT / (name + ".json"))
        preds = read(ROOT / (name + "-lectores.json"))
        base = (
            read(ROOT / (name + "-previo.json"))
            if name in TEST
            else [dict(key=r["key"], event=None) for r in labels]
        )

        def records():
            for r, p, b in zip(labels, preds, base, strict=True):
                assert r["key"] == b["key"] == p["key"]
                yield r, lotes71.previous(p, b["event"], c69, c70), p, None

        gen = records()
    for r, e, p, _ in gen:
        yield r, e or politica71.decide(p["reference"], p["signal"], p["trial"], cfg)[0], p


def archive(name):
    return ROOT / (name + "-nueve.json")


def run(name, nets):
    out = {}
    with np.load(raw(name), allow_pickle=False) as f:
        keys, x = f["keys"], f["x"]
    for i in range(0, len(x), 48):
        pred = inferir72.predict(nets, x[i : i + 48])
        out.update(zip(keys[i : i + 48], pred, strict=True))
    assert len(out) == len(x)
    save(archive(name), out)
    print(name, len(out), flush=True)


def table(name):
    if name in HOLD:
        from politica72 import checked

        checked()
    preds = read(archive(name))
    for r, b, p in baseline(name):
        forecast = preds.pop(r["key"], None)
        assert bool(forecast) == eligible(p.get("reference"), p.get("signal"))
        yield r, b, p, forecast
    assert not preds


if __name__ == "__main__":
    torch.set_num_threads(3)
    stage = sys.argv[1]
    names = {
        "dev": DEV,
        "examen": HOLD,
        "fresco": TEST + ("seguridad",),
        "archivo": DEV[:-2] + LEGACY,
    }.get(stage, sys.argv[2:])
    nets = None
    for name in names:
        if name not in HOLD + DEV + ("piloto",):
            raise ValueError(name)
        if not raw(name).exists():
            if name in SETS:
                while not (ROOT / "puntos" / name / "index.json").exists():
                    time.sleep(2)
            prepare(name)
        if stage in ("archivo", "fresco", "extraer"):
            continue
        if name in HOLD:
            from politica72 import checked

            checked()
        if not archive(name).exists():
            nets = nets or inferir72.load()
            run(name, nets)
