from anatomia228 import choose
import numpy as np
from rutas228 import ROOT, read, write


def summarize(data):
    results = {}
    for method in ["222", "228"]:

        def decide(z):
            return choose(z) if method == "228" else "focused" if z["old"] else None

        rows = []
        for r in data:
            z = r["normal"]
            choice = decide(z)
            if not choice:
                continue
            delta = abs(z["t"] - r["target"])
            dist = float(np.linalg.norm(np.subtract(r["center"], z[choice]["center"])))
            rows.append((dist, delta))
        d, t = np.asarray(rows).reshape(-1, 2).T
        results[method] = dict(
            n=len(data),
            marks=len(rows),
            far=int((d > 6).sum()),
            late=int((t >= 0.15).sum()),
            good=int(((d <= 6) & (t < 0.15)).sum()),
            mae=float(t.mean()) if len(rows) else None,
            camera=sum(bool(decide(r["camera"])) for r in data),
            reverse=sum(bool(decide(r["reverse"])) for r in data),
        )
    return results


if __name__ == "__main__":
    out = {}
    for name, n in [("Piloto228", 64), ("Retirada233", 240)]:
        if not (ROOT / (name + ".json")).exists():
            break
        rows = read(ROOT / (name + ".json"))
        assert len(rows) == len({r["seed"] for r in rows}) == n
        out[name] = dict(
            total=summarize(rows),
            glove=summarize([r for r in rows if r["glove"]]),
            bare=summarize([r for r in rows if not r["glove"]]),
        )
        print(name, out[name]["total"])
    if "Retirada233" in out:
        write(ROOT / "Localizacion.json", out)
