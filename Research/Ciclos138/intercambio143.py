"""Control de dependencia del color posterior. Nunca se usa para elegir la política."""

from bancos138 import CACHE, ROOT, write, folder, load_np
from verificar143 import read
from campo138 import profiles
from inferir140 import infer
import torch, numpy as np


def test():
    rr = read("LecturasEstres.json")
    raw, x, *_ = profiles("estres")
    assert [r["key"] for r in rr] == [r["key"] for r in raw]
    f = load_np(CACHE / "trayectorias/estres.npz")
    lookup = dict(zip(f["keys"], f["recovery"]))
    rows = {(r["seed"], r["slot"]): r for r in rr}
    ids = []
    hands = []
    for h in sorted({r["seed"] for r in rr}):
        for slot in range(0, 8, 2):
            a, b = rows[h, slot], rows[h, slot + 1]
            if a["idx"] is None or b["idx"] is None:
                continue
            assert 6 <= a["T"] < 8 and b["T"] is None
            end = 5.875 + max(r["onset"] - r["start"] for r in (a, b))
            diff = lookup[a["key"]] - lookup[b["key"]]
            if np.max(abs(diff[f["seconds"] <= end])) < 1e-6:
                ids.extend([a["idx"], b["idx"]])
                hands.append(h)
    unique, index = np.unique(hands, return_inverse=True)
    assert len(unique) > 0
    z = x[ids].copy()
    baseline = load_np(folder("estres143") / "140.npz")["hybrid"][ids]
    twin = np.arange(len(z)) ^ 1
    rgb = np.arange(192, 244).reshape(13, 4)[:, :3].reshape(-1)
    draws = np.random.default_rng(143).integers(len(unique), size=(10000, len(unique)))
    results = {}
    for mode in (
        "observed",
        "frozen",
        "swapRGB",
        "swapReferences",
        "spatial",
        "static",
    ):
        v = z.copy()
        if mode == "frozen":
            v[:, 22:] = z[:, 21:22]
        if mode == "static":
            v[:, 1:] = z[:, :1]
        if mode == "swapRGB":
            v[:, 22:, rgb] = z[twin][:, 22:, rgb]
        if mode == "swapReferences":
            v[:, 22:, 178:192] = z[twin, 22:, 178:192]
        if mode == "spatial":
            order = np.random.default_rng(143).permutation(13)
            v[:, :, 192:] = (
                z[:, :, 192:]
                .reshape(len(v), 38, 13, 4)[:, :, order]
                .reshape(len(v), 38, 52)
            )
        q = infer(v, True, False)["hybrid"]
        if mode in ("observed", "frozen", "swapRGB", "swapReferences"):
            np.testing.assert_allclose(q[:, :, :22], baseline[:, :, :22], atol=1e-5)
        if mode == "observed":
            np.testing.assert_allclose(q, baseline, atol=1e-5)
        curve = {}
        for i in (21, 25, 29, 33):
            y = q[:, :, i, 1].mean(1)
            d = y[1::2] - y[::2]
            win = np.where(abs(d) < 1e-6, 0.5, (d > 0).astype(float))
            byhand = np.bincount(index, weights=win) / np.bincount(index)
            interval = np.quantile(byhand[draws].mean(1), [0.025, 0.975])
            curve[str(0.5 + 0.25 * i)] = dict(
                win=float(byhand.mean()),
                ties=int((win == 0.5).sum()),
                pairs=len(d),
                hands=len(unique),
                ci=interval.tolist(),
            )
        results[mode] = curve
        print(mode, curve["8.75"], flush=True)
    return results


if __name__ == "__main__":
    torch.set_num_threads(2)
    write(ROOT / "r143/Intercambio.json", test())
