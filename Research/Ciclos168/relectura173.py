"""Revisar la reproducibilidad de todas las emisiones de 154, 160, 166 y 172."""

from verificar173 import read, suffix, OUT
import json


def verify():
    jobs = [
        (k, r)
        for k, v in suffix.items()
        for r in read("Lecturas" + v + ".json")
        if r["event"]
        or r["prior166"]
        or r["prior160"]
        or r["prior154"]
        or r["idx"] is None
        or r["seed"] % 11 == r["slot"]
    ]
    a = read("Relectura.json")
    assert len(a) == len(jobs)
    for d, (bank, r) in zip(a, jobs, strict=True):
        assert d["key"] == r["key"] and d["bank"] == bank
        assert d["same"] and d["emitted"] == bool(r["event"])
        assert 0 <= d["maxAbs"] < 1e-4
    print(
        len(jobs),
        "MP4",
        sum(r["emitted"] for r in a),
        "emisiones",
        max(r["maxAbs"] for r in a),
        "s",
    )
    twins = json.loads((OUT.parent / "simulador/IntegridadGlobal.json").read_text())[
        "byteIdenticalPairs"
    ]
    for twin in twins:
        source = {r["key"]: r for r in read("LecturasEstres.json")}
        a, b = [source[k] for k in twin["keys"]]
        assert a["T"] and not b["T"]
        assert bool(a["event"]) == bool(b["event"])
        if a["event"]:
            assert abs(a["event"]["t90"] - b["event"]["t90"]) < 1e-4
        print(twin["seed"], a["event"], b["event"])


if __name__ == "__main__":
    verify()
