"""Pruebas secundarias por intervención en descriptores, sin modificar el video."""

import numpy as np, torch
from bancos150 import ROOT, previous, folder, read, write, load_np, policy148
from campo150 import profiles
from lector148 import screen
from inferir152 import infer
from confirmar153 import decide, uncertain


def intervene(x, change, kind):
    out = x.copy()
    t = np.linspace(0, 1, x.shape[1])[:, None]
    common = t * change
    for j in [178, 185, *range(192, 244, 4)]:
        delta = common
        if kind == "minus":
            delta = -common
        if kind == "shaft":
            delta = common if j == 185 else 0.0
        if kind == "ring":
            delta = common if j == 178 else 0.0
        if kind == "nonlinear":
            gain = 1 if j == 178 else (0.5 if j == 185 else 0.8 + 0.2 * np.sin(j))
            delta = gain * (0.45 * np.sin(8 * t) + t * t) * change
        if kind != "original":
            out[:, :, j : j + 3] += delta
    return out


def main():
    torch.set_num_threads(1)
    change = np.array(read(previous.ROOT / "r149/Comun.json")["change"])
    pol = read(ROOT / "r153/Politica.json")
    path = folder("estres155")
    data = load_np(path / "detector.npz")
    rows, x, *_ = profiles("estres")
    x = x.copy()
    x[:, :, :172] = 0
    rr = [r for r in rows if r["idx"] is not None]
    truth = np.array([r["T"] is not None for r in rr])
    keys = np.array([r["key"] for r in rr])
    results = {}
    for k in ["original", "plus", "minus", "ring", "shaft", "nonlinear"]:
        y = intervene(x, change, k)
        n = infer(y, False, False)
        base, m, f, _ = screen(y, policy148())
        risk, conflict = uncertain(y, f["persistent"])
        sel, _ = decide(n, m, f, risk, data["previous"], pol["gate"], conflict)
        if k == "original":
            np.testing.assert_array_equal(sel, data["sel"])
            np.testing.assert_array_equal(data["base"], base)
            orig = n
        delta = np.max(abs(n["vote"] - orig["vote"]), axis=(0, 2))
        if k in ("plus", "minus"):
            assert np.max(delta[2:]) < 1e-4

        def report(q, start):
            return dict(
                positive=int((q & truth).sum()),
                fp=keys[q & ~truth].tolist(),
                new=keys[q & ~truth & ~start].tolist(),
                added=int((q & ~start & truth).sum()),
                lost=int((start & ~q & truth).sum()),
            )

        results[k] = dict(
            maxLogit=delta.tolist(),
            earlier=report(base, data["base"]),
            current=report(sel, data["sel"]),
            extraFP=keys[sel & ~truth & ~base].tolist(),
        )
        print(k, results[k]["current"], flush=True)
    write(
        ROOT / "r155/Intervenciones.json", dict(change=change.tolist(), trials=results)
    )


if __name__ == "__main__":
    main()
