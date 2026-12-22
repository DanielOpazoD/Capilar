"""Control independiente del cambio de color promedio de 13 zonas a iluminación simulada constante."""

from metricas251 import ROOT, read
from comparar251 import groups
import numpy as np, json, sys


def actual():
    from rutas246 import T
    from color247 import reconstruct

    model = read(ROOT / "Color247.json")
    errors = []
    terminal = []
    keys = []
    for k in ["173", "deriva", "estres"]:
        f = T / "entradas" / ("X" + k + ".npz")
        a = np.load(f)
        labels = read(f.with_suffix(".json"))
        active = [r for r in labels if r["index"] is not None]
        assert [r["index"] for r in active] == list(range(len(active)))
        with np.load(T / "banco/luz" / (k + ".npz")) as data:
            ids = {x: j for j, x in enumerate(data["keys"])}
            ix = [ids[r["key"]] for r in active]
            assert data["valid"][ix].all()
            true = (data["rgb"][ix] - data["rest"][ix, None]).mean(2)
        green = reconstruct(a["fields"], model)[:, :, 1]
        v = a["aux"]
        e = abs(np.stack([v[:, :, 5], v[:, :, 6], green], 2) - true[:, :, 1, None])
        errors.append(e.mean(1))
        terminal.append(e[:, -4:].mean(1))
        keys.extend([r["key"] for r in active])
    np.savez_compressed(
        ROOT / "ColorExamen.npz",
        keys=keys,
        error=np.concatenate(errors),
        end=np.concatenate(terminal),
    )


def report(a, mask):
    return dict(
        n=int(mask.sum()),
        green=a["error"][mask].mean(0).tolist(),
        end=a["end"][mask].mean(0).tolist(),
        improved=int((a["error"][mask, 2] < a["error"][mask, 1]).sum()),
    )


def run():
    a = np.load(ROOT / "ColorDesarrollo.npz")
    v = np.load(ROOT / "ColorExamen.npz")
    r = [row for row in groups()[0] if "p" in row]
    assert [row["key"] for row in r] == v["keys"].tolist()
    return dict(
        dev=report(a, np.ones(len(a["slow"]), bool)),
        slowDev=report(a, a["slow"]),
        trial=report(v, np.ones(len(r), bool)),
        slow=report(v, np.array([6 <= (row["T"] or 0) < 8 for row in r])),
        base=report(
            v, np.array([row["contrast"] == 1 and row["T"] is not None for row in r])
        ),
    )


if __name__ == "__main__":
    if "--extraer" in sys.argv:
        actual()
    result = run()
    out = ROOT / "EfectoColor.json"
    if not out.exists():
        out.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    assert read(out) == result
    print([(k, v["n"], np.round(v["green"], 3)) for k, v in result.items()])
