"""Comparar el trayecto individual y por lotes en las transiciones y controles."""

import csv
import json

import lector665
import numpy as np
import torch

from banco671 import WORK
from evaluar671 import good
from inferir674 import predict
from lector674 import adjust, runtime
from reloj673 import interval
from reserva674 import jobs


def individual():
    with np.load(WORK / "examen674.npz") as exam:
        a, b, t = exam["old"], exam["new"], exam["t"]
    changed = good(t, a) != good(t, b)
    alarms = np.isfinite(a) & (t > 8)
    mask = changed | alarms
    mask[np.random.default_rng(674).choice(len(t), 192, replace=False)] = True
    validated = []
    n = 0
    for extra in (False, True):
        for _, _, path in jobs(extra):
            with np.load(path) as data:
                end = n + len(data["old"])
                np.testing.assert_equal(data["old"], a[n:end])
                z, q, pos = [data[k] for k in ("z", "q", "pos")]
                for i in np.flatnonzero(mask[n:end]):
                    before = lector665.predict(z[i], q[i], pos[i], "663C")[0]
                    after = adjust(before, z[i], q[i], pos[i])
                    if before is None:
                        assert (
                            after is None and np.isnan(a[n + i]) and np.isnan(b[n + i])
                        )
                    else:
                        assert np.isfinite(a[n + i]) and np.isfinite(b[n + i])
                        assert good(t[n + i], after) == good(t[n + i], b[n + i])
                        validated.append(
                            (abs(before - a[n + i]), abs(after - b[n + i]))
                        )
                n = end
    if n != len(t):
        raise ValueError("Observaciones incompletas")
    return {
        "individuales": int(mask.sum()),
        "cambiosDeAcierto": int(changed.sum()),
        "alarmasYAnticipadas": int(alarms.sum()),
        "conCifra": len(validated),
        "maxAbs_s": np.max(validated, axis=0).tolist(),
    }


def swift():
    source = WORK.parent / "ciclos660"
    with (source / "PrediccionesSwift664.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    labels = json.loads((source / "swift664.json").read_bytes())
    assert all(a["id"] == b["id"] for a, b in zip(rows, labels, strict=True))
    t = np.array([float(r["T90"]) if r["T90"] else np.inf for r in rows])
    old = np.array([float(r["663C"]) if r["663C"] else np.nan for r in rows])
    families = np.array([int(r["perfil"]) for r in rows])
    with np.load(source / "swift664/raw00000.npz") as raw:
        ix = np.flatnonzero(np.isfinite(old))
        x = [raw[k][ix] for k in ("z", "q", "pos")]
        new = old.copy()
        new[ix] = predict(runtime(), *x, old[ix])
    delta, low, high = interval(t, families, old, new)
    m = np.isfinite(t) & np.isfinite(old)
    return {
        "tomas": len(rows),
        "llegadas": int(np.isfinite(t).sum()),
        "cifrasLlegadas": int(m.sum()),
        "coincidenDecisiones": bool(np.array_equal(np.isfinite(old), np.isfinite(new))),
        "aciertosAntes": int(good(t, old).sum()),
        "aciertosAhora": int(good(t, new).sum()),
        "maeAntes": float(abs(old[m] - t[m]).mean()),
        "maeAhora": float(abs(new[m] - t[m]).mean()),
        "diferencia": [float(x) for x in (delta, low, high)],
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    verification = {"swift": swift(), "reserva": individual()}
    print(verification)
    (WORK / "Verificacion674.json").write_text(
        json.dumps(verification, indent=2, allow_nan=False) + "\n"
    )
