"""Pregunta exploratoria tras el dictamen. ¿En qué tomas gana la familia especializada?"""

from bancos126 import ROOT, read, write, folder, load_np, NEW, names
from verificar131 import suffix
import numpy as np


def compare(k):
    rows = read(ROOT / ("r131/Lecturas" + suffix[names[k]] + ".json"))
    w = load_np(folder(k) / "128.npz")
    rr = [r for r in rows if r["idx"] is not None and r["T"] is not None]
    ii = [r["idx"] for r in rr]
    valid = np.array([r["event"] is not None for r in rr])
    t = np.array([r["T"] for r in rr])
    v = w["refined"][ii, 3]
    z = np.array([r["secondary"]["potential"] for r in rr])

    def metrics(sel):
        def test(d):
            e = abs(t[sel] - d[sel])
            return dict(
                hit=int((e < 0.5).sum()),
                mae=float(e.mean()) if len(e) else None,
                large=int((e >= 1.0).sum()),
            )

        return dict(n=int(sel.sum()), family3=test(v), chosen=test(z))

    mid = (t >= 6) & (t < 8)
    return dict(
        accepted=metrics(valid),
        rejected=metrics(~valid),
        acceptedMid=metrics(mid & valid),
        rejectedMid=metrics(mid & ~valid),
    )


if __name__ == "__main__":
    result = {names[k]: compare(k) for k in NEW}
    write(ROOT / "r131/Especialista.json", result)
    for k, r in result.items():
        print(k, r["accepted"], r["rejected"])
