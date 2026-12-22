"""Reconstruye solo los cuatro bloques sintéticos y verifica su procedencia antes de usarlos."""

import argparse, hashlib, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def arrays(historic, cells):
    # Las 576 filas adicionales del archivo histórico no pertenecen a estas campañas.
    spec = json.loads((HERE / "matrices.json").read_text())
    with np.load(historic, allow_pickle=False) as source:
        assert set(source.files) == set(spec["shapes"])
        data = {k: source[k][: spec["shapes"][k][0]] for k in source}
    for field, a in data.items():
        assert list(a.shape) == spec["shapes"][field]
        assert a.dtype == np.float32 and np.isfinite(a).all()
        assert hashlib.sha256(a.tobytes()).hexdigest() == spec["hashes"][field]
    groups = []
    for cohort, group in [((125, 131, 137), "entrena"), ((143,), "verifica")]:
        x, y = data[group + "_x"], data[group + "_label"]
        offset = 0
        for k in cohort:
            with np.load(cells / f"z{k}.npz", allow_pickle=False) as raw:
                count = len(raw["x"])
                assert count == spec["cohorts"][str(k)]
                idx = slice(offset, offset + count)
                np.testing.assert_array_equal(x[idx], raw["x"])
                np.testing.assert_array_equal(y[idx, :2], raw["y"][:, :2])
                paired = raw["y"][:, 2]
                np.testing.assert_array_equal(
                    y[idx, 2], np.where(paired >= 0, paired + offset, -1)
                )
                groups.append(set(raw["seed"].tolist()))
                offset += count
        assert offset == len(x) and not y[:, 3].any()
    assert len(set.union(*groups)) == sum(map(len, groups))
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--historico", type=Path, required=True)
    ap.add_argument("--celdas", type=Path, required=True)
    ap.add_argument("--destino", type=Path)
    args = ap.parse_args()
    data = arrays(args.historico, args.celdas)
    if args.destino:
        with args.destino.open("xb") as f:
            np.savez_compressed(f, **data)
        print("Archivo SHA-256", hashlib.sha256(args.destino.read_bytes()).hexdigest())
    print("Perfiles verificados", len(data["entrena_x"]), len(data["verifica_x"]))
