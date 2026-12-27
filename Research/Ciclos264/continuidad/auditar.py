"""Auditoría portable. Las posiciones almacenadas son errores, sin imágenes."""

from pathlib import Path
import json, sys
import numpy as np
from resumen import score

root = Path(__file__).resolve().parent


def load(p):
    return json.loads(p.read_text())


def generate(home):
    arrays = {
        k: np.load(home / file)
        for k, file in [
            ("dev", "267dev.npy"),
            ("exam", "267test.npy"),
            ("extension", "extension.npy"),
        ]
    }
    np.savez_compressed(root / "Trayectorias.npz", **arrays)
    a, b = load(home / "transferencia2.json"), load(home / "transferencia.json")
    assert b == {k: a[k] for k in b}
    (root / "Transferencia.json").write_text(json.dumps(a, indent=1) + "\n")


def review():
    d = np.load(root / "Trayectorias.npz")
    dev, exam, extra = [d[k] for k in ("dev", "exam", "extension")]
    assert (
        dev.shape == (24, 4, 121, 4)
        and exam.shape == (64, 4, 121, 4)
        and extra.shape == (24, 4, 121, 3)
    )
    for r in [dev, exam, extra]:
        assert (
            np.all((r[..., 1:] >= 0) | np.isnan(r[..., 1:])) and not np.isinf(r).any()
        )
        mask = np.zeros((4, 121))
        mask[1:3, 48:57] = 1
        mask[3, 48:] = 1
        assert np.all(r[..., 0] == mask[None])
    additional = score(extra[..., [0, 1, 1, 2]])
    for r in additional.values():
        r["recent"] = r.pop("anchors")
        r["anchors"] = r.pop("direct")
        del r["bridge"]
    assert score(exam) == load(root / "Examen.json")
    data = load(root / "Transferencia.json")
    assert data["frames"] == 1080 and data["n"] == 18
    for v in [data[k] for k in ["direct", "bridge", "anchors", "recent"]]:
        assert (
            len(v["perVideo"]) == 18
            and sum(v["perVideo"]) == v["n"]
            and v["within"] <= v["both"] <= v["n"] <= 1080
        )
    results = dict(
        dev=score(dev), exam=score(exam), extension=additional, transfer=data
    )
    out = root / "Seguimiento.json"
    if not out.exists():
        out.write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")
    assert load(out) == results
    for k in ("dev", "exam", "extension"):
        print(k, results[k]["total"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        generate(Path(sys.argv[1]))
    review()
