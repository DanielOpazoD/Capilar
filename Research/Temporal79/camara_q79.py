"""Releer solo la fase previa a los relojes y guardar q por brazo. Sin etiquetas."""

import json
import numpy as np
from camara79 import ARMS, HOME, Lector78, jobs
from entrada78 import FIELDS
from base74 import observed, available
from reposo69 import decode


def run():
    reader = Lector78()
    keys = []
    mat = []
    gates = []
    for i, (path, m, _) in enumerate(jobs()):
        d = HOME / m["key"]
        r = json.loads((d / "res.json").read_text())
        qset = []
        flags = []
        for arm in ARMS:
            t, x = decode(path if arm == "original" else d / (arm + ".mp4"))
            row = reader.observar(t, x)
            q = observed(row.get("vote"), row.get("signal"))
            assert bool(q) == r["arms"][arm]["profile"]
            if q:
                assert abs(q["start"] - r["arms"][arm]["origin"]) < 1.0e-7
            qset.append([q[f] if q else np.nan for f in FIELDS])
            flags.append(available(q))
        mat.append(qset)
        gates.append(flags)
        keys.append(m["key"])
        if not i % 8:
            print(i, flush=True)
    np.savez_compressed(
        HOME / "q79.npz",
        q=np.array(mat, float),
        base74=np.array(gates),
        key=np.array(keys),
        arms=np.array(ARMS),
        fields=np.array(FIELDS),
    )


if __name__ == "__main__":
    run()
