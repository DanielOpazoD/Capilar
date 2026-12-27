"""Análisis exploratorio de sesgo por duración, posterior a la evaluación sellada."""

import json
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def bias(t, estimate):
    out = []
    for lo in np.arange(6.0, 8.0, 0.25):
        ix = (t >= lo) & (t < lo + 0.25) & np.isfinite(estimate)
        residual = estimate[ix] - t[ix]
        out.append(
            dict(
                start=float(lo),
                count=len(residual),
                bias=float(np.mean(residual)) if len(residual) else None,
                hits=int((abs(residual) < 0.5).sum()),
            )
        )
    return out


def median(q):
    w = np.maximum(q[:, :38].astype(float), 1e-10)
    w /= w.sum(1, keepdims=True)
    c = w.cumsum(1)
    j = (c < 0.5).sum(1)
    i = np.arange(len(j))
    return 0.5 + 0.25 * j + 0.25 * (0.5 - c[i, j]) / w[i, j]


def previous():
    build = ROOT.parents[1] / "build"
    history = {}
    for k in (125, 131, 137, 149, 155, 161, 167):
        r = read(build / f"ciclos{k - 5}/estres/registros.json")
        if k < 149:
            y = np.array([e["T"] for e in r if e["T"] is not None])
            history[str(k)] = dict(total=len(y), slow=int(((y >= 6) & (y < 8)).sum()))
            continue
        with np.load(build / f"ciclos186/pred{k}.npz") as f:
            d = dict(zip(f["keys"], median(f["z"].mean(1))))
        keep = [v for v in r if v["T"] is not None and v["key"] in d]
        history[str(k)] = bias(
            np.array([v["T"] for v in keep]), np.array([d[v["key"]] for v in keep])
        )
    return history


def exam():
    rr = [
        r
        for r in read(ROOT / "Lecturas.json")
        if r["bank"] == "estres" and r["T"] is not None and "predictions" in r
    ]
    t = np.array([r["T"] for r in rr])
    out = {
        k: bias(t, np.array([r[k]["t90"] if r[k] else np.nan for r in rr]))
        for k in ["178", "182", "184", "190"]
    }
    out["red"] = bias(t, median(np.array([r["predictions"]["conjunto"] for r in rr])))
    return out


if __name__ == "__main__":
    p = ROOT / "Bordes.json"
    if p.exists():
        d = read(p)
        assert d["exam"] == exam()
    else:
        d = {"exam": exam(), "history": previous()}
        p.write_text(json.dumps(d, indent=1, allow_nan=False) + "\n")
    for k, v in (d["history"] | d["exam"]).items():
        print(
            k,
            v
            if isinstance(v, dict)
            else [round(b["bias"], 3) if b["bias"] is not None else None for b in v],
        )
