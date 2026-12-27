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
    assert info["cycle"] == 189 and info["maxTasks"] == 4 and info["maxRetries"] == 0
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
        program=sha("entrenar189.py"),
        model=sha("../train189.py"),
        input=read("matrices.json")["input"],
    )
    matrix = read("matrices.json")
    for group, n in (("entrena", matrix["n"]), ("verifica", matrix["v"])):
        assert matrix["shapes"][group + "_x"] == [n, 38, 92]
        assert matrix["shapes"][group + "_label"] == [n, 3]
    assert sum(matrix["pairedRows"][str(k)] for k in (125, 131, 137)) > 0
    assert matrix["pairedRows"]["143"] > 0
    pairs = {}
    for i, (card, test) in enumerate(zip(cards, cpu)):
        assert test["index"] == i == card["index"] and card["family"] == i // 2
        assert all(card[k] == v for k, v in info["sources"].items())
        assert sha(f"pesos/{i}.npz") == card["sha256"]
        assert "L4" in card["gpu"] and card["parameters"] == test["parameters"] > 0
        assert 100 <= card["steps"] <= 3000 and card["batch"] == 96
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
        assert test["changed"] > 0
        if card["family"] == 3:
            assert test["detail"] > 0
        else:
            assert test["detail"] == 0 and test["detail_max"] == 0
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
    assert info["usdWithWait"] < 5 and info["usdWithWaitFrom77"] < 100
    diagnostic = read("Sondas.json")
    assert (
        diagnostic["n"] == matrix["v"] and diagnostic["hands"] == matrix["hands"]["143"]
    )
    assert [r["family"] for r in diagnostic["families"]] == list(range(4))
    for row in diagnostic["families"]:
        original = row["original"]
        assert original["paired"] == matrix["pairedRows"]["143"]
        assert original["totalVariation"] == original["maxChange"] == 0
        if row["family"] != 3:
            assert row["gradiente"]["maxChange"] == 0
        else:
            assert row["gradiente"]["maxChange"] > 1e-6
        if row["family"] >= 2:
            assert max(row["forecast"]["gaps"].values()) < 1e-5
        for case in ("gradiente", "referencias", "secuencia", "corona", "cola"):
            field = row[case]
            assert 0 <= field["rps"] <= 1 and 0 <= field["brier"] <= 1
            assert math.isclose(
                field["rps"] - original["rps"], field["change"], abs_tol=1e-9
            )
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
