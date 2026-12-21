"""Auditoría por archivo. Funciona sin NumPy, Torch ni credenciales."""

import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads((HERE / path).read_text())


def sha(path):
    return hashlib.sha256((HERE / path).read_bytes()).hexdigest()


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 207 and info["maxTasks"] == 4 and info["maxRetries"] == 0
    assert info["taskTimeout"] == 900 and info["verified"]
    assert info["close"] == dict(
        jobs=2,
        buckets=2,
        accounts=2,
        repositories=1,
        servicesRestored=True,
        iamRestored=True,
    )
    assert info["sources"] == dict(
        program=sha("entrenar207.py"),
        model=sha("../train207.py"),
        input=read("matrices.json")["input"],
    )
    matrix = read("matrices.json")
    assert (
        matrix["previous"]
        == "b4c3cd3981b1c29c4c9d21c6433b2d06cbdf1435b01f25a0e39d9c691f919b65"
    )
    assert (
        matrix["hashes"]["entrena_x"]
        == "b2306d939764675bc3f75591ea0fd909f1648fd9eb433ad5e609bc07dc8abb7a"
    )
    assert (
        matrix["hashes"]["verifica_x"]
        == "acf071568b156008d427df655db5742a795548f43db2cde4d05f8b5eef451cbe"
    )
    assert math.isclose(info["usdPrior"], 23.879839361262412)
    assert info["plan"] < 3 and info["usdPrior"] + 3 < 100
    for group, n, events, halt, curves, pairs in [
        ("entrena", 6285, 2858, 2054, 5423, 1720),
        ("verifica", 1915, 862, 589, 1819, 480),
    ]:
        assert matrix["shapes"][group + "_x"] == [n, 38, 92]
        assert matrix["shapes"][group + "_label"] == [n, 44]
        row = matrix["labels"][group]
        assert (row["events"], row["halt"], row["available"], row["pairs"]) == (
            events,
            halt,
            curves,
            pairs,
        )
    assert (matrix["n"], matrix["v"]) == (6285, 1915)
    pairs = {}
    for i, (card, test) in enumerate(zip(cards, cpu)):
        assert test["index"] == i == card["index"] and card["family"] == i // 2
        assert all(card[k] == v for k, v in info["sources"].items())
        assert sha(f"pesos/{i}.npz") == card["sha256"]
        assert "L4" in card["gpu"] and card["parameters"] == test["parameters"] > 0
        assert 100 <= card["steps"] <= 3200 and card["batch"] == 96
        assert (
            card["train"] == read("matrices.json")["n"]
            and card["validation"] == read("matrices.json")["v"]
        )
        assert card["steps"] * 96 == card["examples"]
        assert card["history"][-1]["step"] == card["steps"]
        assert (
            card["selected"]
            == test["step"]
            == min(card["history"], key=lambda item: item["verification"])["step"]
        )
        assert min(item["verification"] for item in card["history"]) == test["gpu"]
        assert (
            abs(test["cpu"] - test["gpu"])
            == test["delta"]
            <= 1e-4 * (1 + abs(test["gpu"]))
        )
        assert test["permutation"] < 1e-4 and test["normalization"] < 1e-5
        assert test["changed"] > 0 and 0 <= test["detail_max"] <= 1
        assert test["invertedMargins"] == 0 and test["maxViolation"] <= 2e-6
        assert 0 <= test["preferred"] <= 480 and 0 <= test["controlsOver90"] <= 1053
        assert all(0 <= test[field] <= 1 for field in ["rps", "brierHalf", "brierOne"])
        assert 0 <= test["nearOver90"] <= min(589, test["controlsOver90"])
        assert 0 <= test["eventsOver90"] <= 862 and 0 <= test["nearMean"] <= 1
        assert (
            0 <= test["coverage80"] <= 1
            and test["width80"] > 0
            and test["curveMAE"] >= 0
        )
        assert all(
            0 <= test[field] <= 1
            for field in ["nearBrier", "eventBrier", "nearClassBrier"]
        )
        assert 0 <= test["edgeCovered"] <= test["edgeCount"] == cpu[0]["edgeCount"]
        assert test["edgeWidth"] > 0 and test["edgeMAE"] >= 0
        group = (card["group"], card["worker"])
        assert group == divmod(i % 4, 2)
        pairs.setdefault(group, []).append(card)
    assert info["steps"] == sum(c["steps"] for c in cards)
    assert info["presentations"] == sum(c["examples"] for c in cards)
    assert len(pairs) == 4 and info["gpu"] == {"NVIDIA L4": 4}
    times = [(z[0]["begin"], z[1]["end"]) for z in pairs.values()]
    assert all(z[0]["end"] <= z[1]["begin"] for z in pairs.values())
    instants = sorted({t for a in times for t in a})
    overlap = {}
    for l, r in zip(instants, instants[1:]):
        n = sum(start <= l and r <= end for start, end in times)
        overlap[n] = overlap.get(n, 0) + r - l
    assert (
        info["peak"] == max(overlap) and info["overlapSeconds"] == overlap[info["peak"]]
    )
    regions = info["stages"]
    assert {s["region"] for s in regions} == {"us-central1", "us-east4"} and len(
        regions
    ) == 2
    assert all(
        s["jobs"] == 2 and s["gpu"] == "nvidia-l4" and s["cpu"] == 4 and s["mem"] == 16
        for s in regions
    )
    assert info["rates"] == {"run": 0.0002907, "build": 0.0001}

    def cost(metric):
        return (
            sum(s["jobs"] * s[metric] * info["rates"]["run"] for s in regions)
            + info["build"] * info["rates"]["build"]
        )

    assert math.isclose(cost("seconds"), info["usdByRun"])
    assert math.isclose(cost("client"), info["usdWithWait"])
    assert math.isclose(info["usdPrior"] + cost("client"), info["usdWithWaitFrom77"])
    assert math.isclose(info["plan"], 0.0002907 * 4 * 900 + 0.0001 * 1200)
    assert info["usdWithWait"] < 3 and info["usdWithWaitFrom77"] < 100
    print(
        "Verificado",
        info["steps"],
        "pasos, USD",
        round(info["usdWithWait"], 4),
        "incluida la espera",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Requiere aserciones activas.")
    verify()
