"""Ensayo externo de contraste y relectura desde los MP4 del examen."""

from concurrent.futures import ProcessPoolExecutor
from lectura184 import analyze
from datos180 import ROOT, W, read, write
from comparar185 import paired
from sello184 import verify, digest


def trial(r):
    import torch, numpy as np
    from datos180 import baseline, views
    from inferencia174 import infer as old, neural
    from inferir183 import add, infer
    from lectura184 import emit
    from fisica176 import infer as particle
    from atlas181 import detail
    from mascara181 import clean

    torch.set_num_threads(1)
    path = W / "contraste/reto/clips" / (r["key"] + ".mp4")
    assert digest(path) == r["sha"]
    with np.load(W / "contraste/registro" / (r["key"] + ".npz")) as v:
        assert v["digest"].item() == r["sha"]
        if v["reason"].item() != "ok":
            report = dict.fromkeys(
                ["178", "mediana", "180", "181", "182", "184"]
            ) | dict(route=v["reason"].item())
        else:
            raw = v["raw"][None]
            a = baseline(v["h"].reshape(1), v["g"].reshape(1), old(v["x"][None]))
            xr = clean(raw)
            a["clean"] = 0.5 * (neural(xr)["n"][:, -1] + particle(xr)[:, -1])
            dense = detail(raw)
            a["signal"] = views(dense)
            add(a, infer(dense))
            report = emit(a, read(ROOT / "Politica.json"), [True], [v["onset"].item()])[
                0
            ]
    return dict(
        seed=r["seed"],
        key=r["key"],
        T=r["T"],
        start=r["start"],
        contrast=r["tissue81"],
        **report,
    )


def repeat(r):
    films = list((W / "banco" / r["bank"]).glob("*/clips/" + r["key"] + ".mp4"))
    assert len(films) == 1
    z = analyze(films[0])
    errors = []
    for key in ["178", "180", "181", "182", "184"]:
        assert bool(z[key]) == bool(r[key]), (r["key"], key, z["route"], r["route"])
        if z[key]:
            e = abs(z[key]["t90"] - r[key]["t90"])
            assert e < 0.001
            errors.append(e)
    return dict(key=r["key"], route=r["route"], maximum=max(errors, default=0))


def run():
    verify()
    with ProcessPoolExecutor(5) as pool:
        if not (ROOT / "Pares.json").exists():
            items = read(W / "contraste/Manifiesto.json")
            out = []
            for r in pool.map(trial, items):
                out.append(r)
                if len(out) % 32 == 0:
                    print("MP4 pareados", len(out), flush=True)
            write(ROOT / "Pares.json", out)
        write(ROOT / "Contraste.json", paired(read(ROOT / "Pares.json")))
        rr = read(ROOT / "Lecturas.json")
        keep = {}
        for k in ["173", "deriva", "estres"]:
            for flag in [False, True]:
                for r in [r for r in rr if r["bank"] == k and bool(r["184"]) == flag][
                    :5
                ]:
                    keep[r["key"]] = r
        for r in rr:
            if r["route"] in ("óptica", "red"):
                keep[r["key"]] = r
        write(ROOT / "Relectura.json", list(pool.map(repeat, keep.values())))
    verify()


if __name__ == "__main__":
    run()
