"""Contrastar el camino local completo por video con el lote en identificadores fijos."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from evaluar346 import ROOT, read
from serie342 import B, init


def single(key):
    from lector346 import analyze

    path = B / "clips" / (key + ".mp4")
    return {
        "key": key,
        "sha": sha256(path.read_bytes()).hexdigest(),
        "result": analyze(path),
    }


def run():
    from lector346 import verify

    verify()
    rows = json.loads((B / "examen.json").read_text())
    # Cinco manos de cada cinética. Una recuperación de cada tramo y una detención por tramo.
    keys = [
        rows[i * 5 + j]["key"]
        for i in range(10)
        for j in [(0 if i < 5 else 2) + (i % 2)]
    ]
    keys.extend([rows[4]["key"], rows[39]["key"]])
    with ProcessPoolExecutor(2, initializer=init) as pool:
        records = list(pool.map(single, keys))
    verify()
    (B / "solos.json").write_text(json.dumps(records, allow_nan=False))


def compare():
    records = json.loads((B / "solos.json").read_text())
    batch = {r["key"]: r for r in read("Examen346.csv")}
    assert len(records) == len({r["key"] for r in records}) == 12
    out = []
    for item in records:
        r = batch[item["key"]]
        assert r["sha"] == item["sha"]
        data = {
            "key": r["key"],
            "case": r["case"],
            "band": r["band"],
            "maxError": 0.0,
            "emitted": [],
        }
        for mode in ("base", "fecha", "estricto", "amplio", "libre"):
            v = item["result"].get(mode)
            if mode not in item["result"]:
                assert not r[mode + "_t"] or (
                    mode in ("base", "fecha") and r["valid"] == "False"
                )
                continue
            assert bool(v) == bool(r[mode + "_t"])
            if not v:
                continue
            assert v["side"] == int(r[mode + "_side"])
            data["emitted"].append(mode)
            for field in ("t", "at"):
                diff = abs(v[field] - float(r[mode + "_" + field]))
                assert diff < 0.0001
                data["maxError"] = max(diff, data["maxError"])
        out.append(data)
    (ROOT / "Paridad346.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    if "leer" in sys.argv:
        run()
    else:
        compare()
