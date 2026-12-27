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


def verify_contrasts(cards, digest):
    info = read("Estres.json")
    assert info["input"] == digest
    assert info["weights"] == [c["sha256"] for c in cards]
    assert info["script"] == sha("estres.py")
    assert info["inference"] == sha("../inferir258.py")
    assert (
        info["hands"]
        == sha("Manos.json")
        == "49bba9f4ccae90893eb2c2bc241f45cf162e38ab5fed5e4f8d968ee9c326827c"
    )
    mappings = read("Manos.json")
    assert mappings["source"] == sha("manos258.py")
    used = set()
    for key, n, m in (("factorial", 96, 8), ("variants", 95, 4)):
        rows = mappings[key]
        assert len(rows) == n and all(len(r) == m for r in rows)
        for row in rows:
            for idx in row:
                assert idx not in used and 0 <= idx < 1915
                used.add(idx)
    assert info["seed"] == 258055 and info["bootstrap"] == 4096
    assert 0 <= info["shapleyResidual"] < 1e-10
    families = info["families"]
    assert [z["family"] for z in families] == list(range(4))
    for z in families:
        raw = z["raw"]
        assert (
            0
            <= raw["hitsHigh"]
            <= min(raw["eventsHigh"], raw["hits"])
            <= max(raw["eventsHigh"], raw["hits"])
            <= 862
        )
        assert (
            0 <= raw["borderHigh"] <= min(284, raw["controlsHigh"])
            and raw["controlsHigh"] <= 1053
        )
        assert (
            0 <= raw["ordered"] <= 480
            and abs(raw["bias"]) <= raw["mae"] + 1e-6
            and raw["mae"] <= 10
        )
        assert 0 <= raw["brier"] <= 1 and 0 <= raw["haltBrier"] <= 1
        k = z["timing"]
        assert k["hands"] == 95 and 0 <= k["ordered"] <= 190
        assert (
            0 < k["targetMean"] < 10
            and 0 <= k["meanError"] <= 20
            and 0 <= k["reboundDrift"] <= 10
        )
        assert abs(k["recovered"] - 1) * k["targetMean"] <= k["meanError"] + 1e-6
        v = z["movement"]
        assert v["hands"] == v["slow"] == 96
        assert 0 <= v["joint"] <= v["accurateHigh"] <= v["hitsMoving"] <= 192
        assert (
            0 <= v["ordered"] <= 192 and 0 <= v["large"] <= 192 and 0 <= v["p95"] < 10
        )
        assert v["highMoving"] == v["highStill"] + v["added"] - v["removed"]
        assert (
            0 <= v["added"] <= v["highMoving"] <= 192
            and 0 <= v["removed"] <= v["highStill"] <= 192
        )
        avg = v["average"]
        assert math.isclose(avg["absoluteShift"], sum(v["shiftByLight"]) / 2)
        assert abs(avg["signedShift"]) <= avg["absoluteShift"] + 1e-9
        assert abs(avg["maeMoving"] - avg["maeStill"]) <= avg["absoluteShift"] + 1e-9
        assert (
            avg["hitMoving"] == v["hitsMoving"] / 192
            and avg["hitStill"] == v["hitsStill"] / 192
        )
        assert avg["incorrectHigh"] == v["highMoving"] / 192
        assert set(z["regions"]) == {"center", "rim", "references"}
        rows = list(z["regions"].values())
        assert math.isclose(
            sum(r["signedTime"] for r in rows), avg["signedShift"], abs_tol=1e-8
        )
        assert sum(r["absTime"] for r in rows) >= avg["absoluteShift"] - 1e-8
        assert sum(r["absCross"] for r in rows) >= avg["probShiftEvent"] - 1e-8
        assert sum(r["absControl"] for r in rows) >= avg["probShiftControl"] - 1e-8
    for name, w in {
        "invariance": [-0.5, 0.5, -0.5, 0.5],
        "regional": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "invariantVsBasic": [-1, 1, 0, 0],
        "combinedVsRegional": [0, 0, -1, 1],
        "combinedVsBasic": [-1, 0, 0, 1],
    }.items():
        values = info["contrasts"][name]
        means = [z["movement"]["average"] for z in families]
        assert all(values.keys() == a.keys() for a in means)
        for k, (estimate, lo, hi) in values.items():
            assert math.isfinite(lo) and math.isfinite(hi) and lo <= hi
            assert math.isclose(
                estimate,
                sum(a[k] * weight for a, weight in zip(means, w)),
                abs_tol=1e-9,
            )


def verify_transitions():
    transitions = read("Transiciones.json")
    assert transitions["source"] == sha("transiciones258.py") and transitions[
        "stress"
    ] == sha("Estres.json")
    families = read("Estres.json")["families"]
    assert len(transitions["results"]) == 4
    for j, z in enumerate(transitions["results"]):
        assert z["family"] == j
        for key, subset, field in [
            ("controls", "raw", "controlsHigh"),
            ("events", "raw", "eventsHigh"),
            ("correct", "raw", "hitsHigh"),
            ("movingControls", "movement", "highMoving"),
            ("movingCorrect", "movement", "accurateHigh"),
        ]:
            d = z[key]
            assert all(isinstance(v, int) and v >= 0 for v in d.values())
            assert d["shared"] + d["removed"] == families[0][subset][field]
            assert d["shared"] + d["added"] == families[j][subset][field]
            if j == 0:
                assert d["added"] == d["removed"] == 0


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 258 and info["maxTasks"] == 4 and info["maxRetries"] == 0
    assert info["taskTimeout"] == 900 and info["verified"]
    assert info["close"] == {
        "jobs": 2,
        "buckets": 2,
        "accounts": 2,
        "repositories": 1,
        "servicesRestored": True,
        "iamRestored": True,
    }
    closure = read("Cierre.json")
    assert closure["beforeServices"] == closure["afterServices"] == 37
    assert closure["beforeRoles"] == closure["afterRoles"] == 4
    assert (
        closure["serviceDelta"]
        == closure["roleDelta"]
        == closure["extraArtifactRole"]
        == closure["pilotBuckets"]
        == 0
    )
    assert closure["removed"] == dict(jobs=2, buckets=2, registry=1, accounts=2)
    assert info["sources"] == {
        "program": sha("entrenar258.py"),
        "model": sha("../train258.py"),
        "input": read("matrices.json")["input"],
    }
    # Manifiesto de 258 fijado antes de entrenar esta serie.
    assert (
        sha("matrices.json")
        == "04d93d0af930d3292eb31a6d088ba2f5dd03de9e78769c41d08f6d2bf40cbba6"
    )
    matrix = read("matrices.json")
    assert (
        matrix["previous"]
        == "b4c3cd3981b1c29c4c9d21c6433b2d06cbdf1435b01f25a0e39d9c691f919b65"
    )
    assert (
        matrix["hashes"]["entrena_x"]
        == "c5698a548d7cde2fc88b32564223397ea5780346775e2d8bd63080579db48885"
    )
    assert (
        matrix["hashes"]["verifica_x"]
        == "acf071568b156008d427df655db5742a795548f43db2cde4d05f8b5eef451cbe"
    )
    assert math.isclose(info["usdPrior"], 27.61402781340635)
    assert info["plan"] < 6 and info["usdPrior"] + 6 < 100
    for group, n, events, halt, curves, pairs in [
        ("entrena", 5709, 2570, 1844, 5423, 1432),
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
    assert (matrix["n"], matrix["v"]) == (5709, 1915)
    pairs = {}
    for i, (card, test) in enumerate(zip(cards, cpu)):
        assert test["index"] == i == card["index"] and card["family"] == i // 2
        assert all(card[k] == v for k, v in info["sources"].items())
        assert sha(f"pesos/{i}.npz") == card["sha256"]
        assert "L4" in card["gpu"] and card["parameters"] == test["parameters"] > 0
        assert card["parameters"] == (372764 if i >= 4 else 356283)
        assert card["invariant"] == (i // 2 in (1, 3))
        assert card["regional"] == (i >= 4)
        assert card["initializationSeed"] == 2160073 + i % 2
        assert card["perturbationSeed"] == 258107 + i % 2
        assert card["motionSeed"] == 258151 + i % 2
        assert card["additionalViews"] == 24 * card["steps"]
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
    verify_contrasts(cards, matrix["input"])
    verify_transitions()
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
    assert info["usdWithWait"] < 6 and info["usdWithWaitFrom77"] < 100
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
