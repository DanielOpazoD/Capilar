"""Perturbación de modo común con amplitud histórica. Análisis secundario."""

import numpy as np
import torch
from bancos144 import source, ROOT, read, write
from campo144 import profiles, truth
from inferir146 import infer
from referencias144 import optics, merge
from lector148 import screen
from verificar149 import read as result


def main():
    torch.set_num_threads(1)
    policy = read(ROOT / "r147/Politica.json")
    development = np.load(source("estres143") / "x.npy")

    def common(a):
        return 0.5 * (a[:, :, 178:181] + a[:, :, 185:188])

    # Magnitud anclada en la mediana histórica de la variación absoluta
    # entre el primer y último segundo. Sentidos opuestos, mismos casos.
    light = common(development)
    size = np.median(abs(light[:, -4:].mean(1) - light[:, :4].mean(1)), 0)
    phase = np.linspace(0, 1, 38, dtype="f")[:, None]
    perturb = phase * size * np.array([1.0, 0.75, 0.5], dtype="f")
    rr, x, *_ = profiles("estres")
    x = x.copy()
    x[:, :, :172] = 0
    assert len(x) == len(rr) == 768
    d, c = truth("estres", rr)
    observed = result("LecturasEstres.json")
    assert [r["key"] for r in rr] == [r["key"] for r in observed]
    positive = np.array([r["T"] is not None for r in rr])
    before = np.array([r["event"] is not None for r in observed])
    ok = positive & np.array(
        [r["onset"] - r["start"] + 5.875 < (r["T"] or 0) for r in rr]
    )
    out = dict(change=perturb[-1].tolist(), fixedWindow=int(ok.sum()), trials={})
    for label, sign in [("original", 0), ("plus", 1), ("minus", -1)]:
        a = x.copy()
        for j in [178, 185, *range(192, 244, 4)]:
            a[:, :, j : j + 3] += sign * perturb
        accepted, m, obs, o = screen(a, policy)
        if not sign:
            np.testing.assert_array_equal(accepted, before)
        z = infer(a, True, False)
        value, _, _ = merge(z, o)
        e = np.abs(np.concatenate([z["level"], value[:, None]], 1) - d[:, None])
        rgb = np.abs(z["clean"] - c[:, None]) * 16
        out["trials"][label] = dict(
            valid=int((accepted & positive).sum()),
            controls=[r["key"] for r, q in zip(rr, accepted & ~positive) if q],
            added=int((accepted & ~before).sum()),
            lost=int((before & ~accepted).sum()),
            beforeT90=e[ok, :, 21].mean(0).tolist(),
            colorBeforeT90=rgb[ok, :, 21].mean((0, 2)).tolist(),
            terminal=e[positive, :, -3:].mean((0, 2)).tolist(),
        )
    write(ROOT / "r149/Comun.json", out)
    print(out)


if __name__ == "__main__":
    main()
