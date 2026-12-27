"""Corrección exploratoria de tiempo. No cambia la puerta de admisión."""

import argparse
from pathlib import Path
import json
from previo80 import sense
from lector82 import Lector82
from datos82 import from_video
from inferir82 import predict
from selector82 import votes, weights
from politica82 import policy, decide
from replica.correccion import corrected


class Lector82B(Lector82):
    def analizar(self, path):
        path = Path(path)
        if not path.is_file():
            raise ValueError("Archivo ausente")
        row, full = sense(path)
        if full is None:
            return dict(
                base=row["event"],
                event=row["event"],
                adjusted=row["event"],
                reason="sin perfil",
            )
        r = dict(idx=0, prior=row["event"], onset=float(row["seg"]["start"]))
        x, z, old, phys = from_video([r], full[None])
        net = predict(self.nets, x)
        v = votes(z, old, phys, net, weights())[0]
        event, reason = decide(r["base"], r["onset"], v, policy())
        b = corrected(event, r["onset"], net[0], v)
        return dict(base=r["base"], event=event, adjusted=b, reason=reason)


if __name__ == "__main__":
    a = argparse.ArgumentParser(
        description="82B. Investigación retrospectiva sin validación clínica."
    )
    a.add_argument("archivos", nargs="+")
    reader = Lector82B()
    for i, path in enumerate(a.parse_args().archivos, 1):
        out = reader.analizar(path)
        result = {
            label: (out[k] or {}).get("t90")
            for k, label in [("base", "81"), ("event", "82"), ("adjusted", "82B")]
        }
        print(
            json.dumps(
                dict(toma=i, experimental=True, t90=result, motivo=out["reason"]),
                allow_nan=False,
                ensure_ascii=False,
            )
        )
