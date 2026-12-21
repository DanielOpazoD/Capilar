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


def verify_degradation(cards, digest):
    doc = read("Estres.json")
    assert doc["input"] == digest and doc["seed"] == 2169001
    assert doc["profiles"] == 1915 and doc["crossings"] == 862
    assert doc["weights"] == [c["sha256"] for c in cards]
    assert doc["inference"] == sha("../inferir236.py")
    assert doc["script"] == sha("estres.py")
    assert set(doc["tests"]) == {
        "clean",
        "levels",
        "temporal",
        "combined",
        "halo",
        "shaft",
        "both",
        "low",
        "jitter",
        "lowJitter",
        "global",
        "glint",
        "ring",
        "glintRing",
        "occluded",
        "hiddenQuality",
        "switch",
        "reverse",
        "gradient",
    }
    historical = "../../Ciclos228/nube/Estres.json"
    assert (
        sha(historical)
        == "00a052de8d6cc420bb58350b031efb433312d4f23110e9b6057cad6ddace5f28"
    )
    past = read(historical)
    assert past["input"] == digest and past["seed"] == doc["seed"]
    assert set(past["tests"]) == set(doc["tests"]) - {"switch", "reverse", "gradient"}
    assert (
        set(doc["fixed"])
        == set(doc["references"]["weightHalo"])
        == {
            "clean",
            "halo",
            "shaft",
            "both",
            "switch",
            "reverse",
            "gradient",
            "glintRing",
        }
    )
    for tag, scores in doc["fixed"].items():
        w = doc["references"]["weightHalo"][tag]
        assert len(w) == 2 and all(
            len(z) == 38 and all(0.07999 <= v <= 0.92001 for v in z) for z in w
        )
        assert [u["family"] for u in scores] == [1, 3]
        for row in scores:
            real = doc["tests"][tag][row["family"]]
            assert real["hits"] + row["gained"] - row["lost"] == row["hits"]
            assert real["over90"] + row["added"] - row["removed"] == row["over90"]
    for tag, n in [("stable", 38), ("early", 19), ("late", 19)]:
        row = doc["references"][tag]
        assert set(row) == {"mean", "positive", "negative"}
        for data in row.values():
            assert len(data) == 2 and all(
                len(z) == n and all(abs(v) <= 1 for v in z) for z in data
            )
        for a, b in zip(row["positive"], row["negative"]):
            assert all(0 <= x and 0 <= y and x + y <= 1.000001 for x, y in zip(a, b))
    memory = read("Memoria.json")
    assert memory["script"] == sha("memoria236.py") and memory["stress"] == sha(
        "Estres.json"
    )
    assert memory["families"] == [1, 3]
    assert (
        len(memory["injectedAmplitude"]) == 2 and min(memory["injectedAmplitude"]) > 0
    )
    assert set(memory["interventions"]) == {"full", "half", "local"}
    for mode, d in memory["interventions"].items():
        assert set(d) == {"stable", "early", "late"}
        for part, values in d.items():
            assert set(values) == {"mean", "positive", "negative"}
            for k, vector in values.items():
                assert len(vector) == 2 and all(abs(t) <= 1 for t in vector)
                if mode == "full":
                    for i, expected in enumerate(doc["references"][part][k]):
                        assert math.isclose(
                            sum(expected) / len(expected), vector[i], abs_tol=1e-6
                        )
    assert set(memory["localVsFull"]) == {"clean", "halo", "shaft", "switch", "reverse"}
    for tag, rows in memory["localVsFull"].items():
        assert [u["family"] for u in rows] == [1, 3]
        for row in rows:
            real = doc["tests"][tag][row["family"]]
            assert real["hits"] + row["gained"] - row["lost"] == row["hits"]
            assert real["over90"] + row["added"] - row["removed"] == row["over90"]
            assert (
                0 <= row["hits"] <= 862
                and 0 <= row["over90"] <= 1053
                and 0 <= row["mae"] <= 10
            )
    assert set(doc["optical"]) == set(doc["tests"])
    for row in doc["optical"].values():
        assert 0 <= row["meanMix"] <= 0.95
        assert 0 <= row["fractionAboveHalf"] <= 1
    for tag, data in doc["tests"].items():
        assert len(data) == 4
        for family, row in enumerate(data):
            assert row["family"] == family
            assert 0 <= row["pairs"] <= 480
            assert 0 <= row["ties"] <= 480 - row["pairs"]
            table = row["pairTable"]
            assert sum(table.values()) == 480 and min(table.values()) >= 0
            assert table["both"] + table["onlyControl"] <= row["over90"]
            assert table["both"] + table["onlyEvent"] <= row["events90"]
            assert 0 <= row["over90"] <= 1053
            assert 0 <= row["controls99"] <= row["over90"]
            assert 0 <= row["events90"] <= 862
            assert 0 <= row["events99"] <= row["events90"]
            assert row["hits"] == sum(z["hit"] for z in row["duration"])
            assert [z["n"] for z in row["duration"]] == [110, 178, 478, 96]
            assert all(0 <= z["hit"] <= z["n"] for z in row["duration"])
            assert 0 <= row["brier"] <= 1 and 0 <= row["rps"] <= 1
            assert 0 <= row["mae"] <= 10 and 0 <= row["displacement"] <= 10
            prev = doc["tests"]["clean"][family]
            assert prev["hits"] - row["lost"] + row["gained"] == row["hits"]
            assert prev["over90"] + row["added"] - row["removed"] == row["over90"]
            contrast = row["vsFamily0"]
            assert all(v >= 0 for v in contrast.values())
            assert (
                data[0]["over90"]
                + contrast["newHighControls"]
                - contrast["removedHighControls"]
                == row["over90"]
            )
            assert (
                data[0]["hits"] + contrast["newHits"] - contrast["lostHits"]
                == row["hits"]
            )
            if family == 0:
                assert sum(contrast.values()) == 0
            assert 0 <= row["maxChange"] <= 1
            if tag == "global" and family in (1, 3):
                assert row["maxChange"] < 1e-4
            if tag == "clean":
                assert row["displacement"] == 0


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 236 and info["maxTasks"] == 4 and info["maxRetries"] == 0
    assert info["taskTimeout"] == 900 and info["verified"]
    assert info["close"] == {
        "jobs": 2,
        "buckets": 2,
        "accounts": 2,
        "repositories": 1,
        "servicesRestored": True,
        "iamRestored": True,
    }
    assert info["sources"] == {
        "program": sha("entrenar236.py"),
        "model": sha("../train236.py"),
        "input": read("matrices.json")["input"],
    }
    # Manifiesto del 207 fijado antes de entrenar esta serie.
    assert (
        sha("matrices.json")
        == "50d71588e807496017b5257668e61b1548775f56c4261b7bbf09ad2f3f9dbef3"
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
    assert math.isclose(info["usdPrior"], 25.86404095084506)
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
        assert card["parameters"] == (300930 if i // 2 in (1, 3) else 299833)
        assert card["spectral"] == (i // 2 in (1, 3))
        assert card["anatomical"] == (i >= 4)
        assert card["initializationSeed"] == 2160073 + i % 2
        assert card["perturbationSeed"] == (236107 + i % 2 if i >= 2 else None)
        assert card["samplingSeed"] == 216302 + i % 2
        assert 0 <= test["clearGap"] <= test["positiveGap"] <= 480
        assert test["pairedLoss"] >= 0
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
        strata = test["strata"]
        assert [z["start"] for z in strata] == [0, 3, 6, 8]
        assert [z["n"] for z in strata] == [110, 178, 478, 96]
        assert sum(z["over90"] for z in strata) == test["eventsOver90"]
        for z in strata:
            assert 0 <= z["hitOver99"] <= z["over99"] <= z["over90"] <= z["n"]
            assert z["hitOver99"] <= z["hit"] <= z["n"]
            assert z["avgHalf"] <= z["avgCross"] + 2e-6
        group = (card["group"], card["worker"])
        assert group == divmod(i % 4, 2)
        pairs.setdefault(group, []).append(card)
    verify_degradation(cards, matrix["input"])
    assert info["steps"] == sum(c["steps"] for c in cards)
    assert info["presentations"] == sum(c["examples"] for c in cards)
    assert len(pairs) == 4 and info["gpu"] == {"NVIDIA L4": 4}
    times = [(z[0]["begin"], z[1]["end"]) for z in pairs.values()]
    assert all(z[0]["end"] <= z[1]["begin"] for z in pairs.values())
    instants = sorted({t for a in times for t in a})
    overlap = {}
    for k, r in enumerate(instants[1:]):
        l = instants[k]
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
