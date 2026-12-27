"""Auditoría por archivo. Funciona sin NumPy, Torch ni credenciales."""

import hashlib
import json
import math
import zipfile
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
    assert doc["inference"] == sha("../inferir252.py")
    assert doc["script"] == sha("estres.py")
    historical = "Estres250.json"
    assert (
        sha(historical)
        == "5ee23830c691f814885b09294177d1dda0f90e34f05e0d7431d8a901dec79d6e"
    )
    past = read(historical)
    assert past["input"] == digest and past["seed"] == doc["seed"]
    assert set(doc["tests"]) == set(past["tests"]) | {
        "latePlus",
        "lateMinus",
        "frozenTail",
    }
    previous = read("Referencia.json")
    assert previous["script"] == sha("referencia250.py")
    assert previous["input"] == digest and previous["stress"] == doc["script"]
    assert previous["weights"] == past["weights"][2:4]
    assert doc["reference"] == sha("Referencia.json")
    assert set(previous["tests"]) == set(doc["tests"]) and len(doc["tests"]) == 32

    def verify_slow(s):
        assert s["n"] == 288
        assert 0 <= s["joint"] <= s["correctAndHigh"] <= s["hits"] <= 288
        assert 0 <= s["ordered"] <= 288 and 0 <= s["controlHigh"] <= 288
        assert 0 <= s["mae"] <= 10 and abs(s["bias"]) <= s["mae"] + 1e-7
        assert 0 <= s["contradictions"] <= 1915 and abs(s["medianGap"]) <= 1 + 1e-6

    for tag, z in previous["tests"].items():
        verify_slow(z["slow"])
        if tag in past["tests"]:
            for k in ("hits", "over90", "mae"):
                assert math.isclose(z[k], past["tests"][tag][1][k], abs_tol=1e-5)

    def verify_boundary(z):
        assert z["count"] == 284 and z["pairs"] == 178 and z["late"] == 166
        assert 0 <= z["pairsHigh"] <= z["over90"] <= 284
        assert 0 <= z["explicit"] <= z["joint"] <= z["hitHigh"] <= z["eventHigh"] <= 178
        assert (
            z["explicit"] <= z["haltHigh"] <= 178
            and z["hitHigh"] <= z["eventHit"] <= 178
        )
        assert z["ordered"] + z["ties"] <= 178 and abs(z["gap"]) <= 1 + 2e-6
        assert z["meanCross"] + z["meanHalt"] <= 1 + 2e-6
        assert 0 <= z["brier"] <= 1 and 0 <= z["haltBrier"] <= 1

    def verify_comparison(row, other, changes):
        verify_boundary(other["boundary"])
        assert (
            row["boundary"]["over90"]
            == other["boundary"]["over90"]
            + changes["edgeAdded"]
            - changes["edgeRemoved"]
        )
        assert (
            changes["edgeAdded"] <= changes["added"]
            and changes["edgeRemoved"] <= changes["removed"]
        )
        assert row["hits"] == other["hits"] + changes["gained"] - changes["lost"]
        assert row["over90"] == other["over90"] + changes["added"] - changes["removed"]

    blend = read("Mezcla.json")
    assert blend["source"] == sha("mezcla252.py") and blend["stress"] == sha(
        "Estres.json"
    )
    assert len(blend["results"]) == 4
    for row, baseline in zip(blend["results"], doc["tests"]["clean"]):
        assert row["revised"]["hits"] == baseline["hits"]
        assert row["fixed"]["hits"] == baseline["foundation"]["hits"]
        assert row["all"]["n"] == 1915 and row["events"]["n"] == 862
        assert row["eventsHigh"]["n"] == baseline["events90"]
        assert math.isclose(
            row["all"]["maximum"], baseline["foundation"]["ensembleMax"], abs_tol=1e-5
        )
        for k in ("all", "events", "eventsHigh", "bothHigh"):
            assert 0 <= row[k]["moved"] <= row[k]["n"]
            assert 0 <= row[k]["p95"] <= row[k]["maximum"]
    pairs = read("Parejas.json")
    assert pairs["source"] == sha("parejas252.py")
    assert pairs["input"] == digest and pairs["weights"] == doc["weights"]
    assert pairs["historical"] == previous["weights"]
    assert (pairs["pairs"], pairs["edge"]) == (480, 178)
    assert set(pairs["tests"]) == {
        "original",
        "early",
        "late",
        "tail",
        "reference",
        "center",
        "rim",
        "all",
    }
    for code, d in pairs["tests"].items():
        assert len(d["scores"]) == 5 and 0 <= d["identical"] <= 178
        for j, q in enumerate(d["scores"]):
            assert (
                0 <= q["ordered"] + q["ties"] <= 178 and abs(q["gapMean"]) <= 1 + 2e-6
            )
            if code == "all":
                assert d["identical"] == q["ties"] == 178 and q["gapMax"] <= 1e-6
            if code == "original":
                source = (
                    previous["tests"]["clean"]
                    if j == 0
                    else doc["tests"]["clean"][j - 1]
                )
                assert math.isclose(
                    q["gapMean"], source["boundary"]["gap"], abs_tol=1e-5
                )
    assert [v["family"] for v in doc["sensitivity"]] == list(range(4))
    for v in doc["sensitivity"]:
        assert -1 <= v["correlation"] <= 1
        assert all(
            0 <= v[k] <= 1 for k in ("prediction", "mean", "mse", "mae", "constant")
        )
        bins = v["quartiles"]
        assert [r["n"] for r in bins] == [479, 479, 479, 478]
        assert [r["prediction"] for r in bins] == sorted(r["prediction"] for r in bins)
        for k, stat in [("prediction", "prediction"), ("observed", "mean")]:
            assert math.isclose(
                sum(r["n"] * r[k] for r in bins) / 1915, v[stat], abs_tol=1e-7
            )
    for tag, data in doc["tests"].items():
        assert len(data) == 4
        for family, row in enumerate(data):
            assert row["family"] == family
            verify_slow(row["slow"])
            assert row["slow"]["contradictions"] == 0
            assert row["slow"]["hits"] <= row["duration"][2]["hit"]
            assert row["slow"]["controlHigh"] <= row["over90"]
            base = previous["tests"][tag]
            changes = row["vs250"]
            assert all(c >= 0 for c in changes.values())
            verify_boundary(row["boundary"])
            verify_comparison(row, base, changes)
            if tag in ("clean", "low", "fade", "greenMinus", "lateMinus", "frozenTail"):
                entry = row["foundation"]
                verify_comparison(row, entry, entry["versus"])
                assert 0 <= entry["maxChange"] <= 1e-4
                assert 0 <= entry["ensembleShift"] <= entry["ensembleMax"] <= 10
            assert base["hits"] + changes["gained"] - changes["lost"] == row["hits"]
            assert (
                base["over90"] + changes["added"] - changes["removed"] == row["over90"]
            )
            p = row["plateau"]
            assert (p["known"], p["positive"]) == (1819, 583)
            assert math.isclose(
                p["constant"], (583 / 1819) * (1 - 583 / 1819), abs_tol=1e-8
            )
            assert all(0 <= p[k] <= 1 for k in ("brier", "nearBrier"))
            assert 0 <= p["recall90"] <= 583
            assert 0 <= p["nearRecall90"] <= 589
            assert 0 <= p["nearFalse90"] <= 1915 - 589
            assert 0 <= p["halted"] <= p["false90"] <= 1819 - 583
            assert 0 <= p["highOnHalt"] <= row["over90"]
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
            if tag == "global":
                assert row["maxChange"] < 1e-4
            if tag == "clean":
                assert row["displacement"] == 0


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 252 and info["maxTasks"] == 4 and info["maxRetries"] == 0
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
        "program": sha("entrenar252.py"),
        "model": sha("../train252.py"),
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
    assert math.isclose(info["usdPrior"], 27.148821058395182)
    assert info["plan"] < 5 and info["usdPrior"] + 5 < 100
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
        assert card["parameters"] == (403558 if i // 2 in (1, 3) else 395390)
        assert card["regional"] == (i // 2 in (1, 3))
        assert card["hard"] == (i >= 4)
        assert card["initializationSeed"] == 2160073 + i % 2
        assert card["perturbationSeed"] == 250107 + i % 2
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
    # El reloj es idéntico por semilla en los cuatro brazos. Comprobar también
    # los tensores sin NumPy y el paso de selección, además de la huella del archivo.
    for seed in (0, 1):
        states = []
        for index in range(seed, 8, 2):
            with zipfile.ZipFile(HERE / f"pesos/{index}.npz") as arrays:
                state = {
                    name: hashlib.sha256(arrays.read(name)).hexdigest()
                    for name in arrays.namelist()
                    if not name.startswith(("referee.", "sensitivity."))
                }
                assert (
                    "date.2.weight.npy" in state and "trajectory.2.weight.npy" in state
                )
                states.append(state)
            assert cards[index]["selected"] == cards[seed]["selected"]
        assert all(state == states[0] for state in states)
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
    assert info["usdWithWait"] < 5 and info["usdWithWaitFrom77"] < 100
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
