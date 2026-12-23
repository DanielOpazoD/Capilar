"""Volver a decodificar muestras con la ruta original, sin reutilizar registros de 334R."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from serie342 import init

from banco354 import HERE, B
from lector358 import analyze, verify
from preparar355 import ready


def one(row):
    p = B / "clips" / (row["key"] + ".mp4")
    assert sha256(p.read_bytes()).hexdigest() == row["sha"]
    data, _ = analyze(p)
    dif = 0
    for k, v in data.items():
        assert bool(v) == bool(row[k + "_t"]), row["key"]
        if v:
            assert v["side"] == int(row[k + "_side"])
            dif = max(
                dif,
                abs(v["t"] - float(row[k + "_t"])),
                abs(v["at"] - float(row[k + "_at"])),
            )
    assert dif < 0.0001, (row["key"], dif)
    return {
        "key": row["key"],
        "maxError": dif,
        "accepted": bool(data["principal"]),
        "added": bool(data["principal"] and not data["base"]),
    }


def sample(tag):
    src = HERE / (tag + "358.csv")
    ready(src)
    with src.open() as f:
        rr = list(csv.DictReader(f))
    assert len(rr) in (640, 320)
    cases = rr[:128:17]
    for test in (
        lambda r: r["principal_t"] and not r["base_t"],
        lambda r: r["selector_t"] != r["base_t"],
        lambda r: r["base_t"],
    ):
        match = next((r for r in rr if r not in cases and test(r)), None)
        if match:
            cases.append(match)
    return cases


if __name__ == "__main__":
    verify()
    rows = []
    with ProcessPoolExecutor(4, initializer=init) as pool:
        for tag in ("Examen", "Replica"):
            rows.extend(pool.map(one, sample(tag)))
            print(tag, len(rows), flush=True)
    verify()
    (HERE / "Paridad358.json").write_text(json.dumps(rows, indent=2) + "\n")
