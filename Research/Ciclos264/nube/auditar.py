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


def verify_scores(cards, digest):
    data = read("Estres.json")
    info = read("Pares.json")
    assert info["script"] == sha("pares265.py")
    assert info["bank"] == digest == data["bank"]
    assert (
        data["inputs"]
        == sha("Pares.json")
        == "09761679ca943d98f7ea897f63656e9018b9a1afe07dca1813078215b4fb200a"
    )
    assert data["inference"] == sha("../inferir265.py") and data["source"] == sha(
        "estres.py"
    )
    assert data["weights"] == [z["sha256"] for z in cards]
    assert data["seed"] == 265053 and data["bootstrap"] == 4096
    assert info["rows"]["entrena"] == dict(
        total=5709,
        hands=716,
        paired=1432,
        range=764,
        prefix=595,
        distinct=593,
        indistinguishable=2,
        hardHands=173,
    )
    v = info["rows"]["verifica"]
    assert (
        len(v["hand"]) == v["total"] == 1915
        and v["hands"] == len(set(v["hand"])) == 240
    )
    assert v["paired"] == 480 and v["range"] == 238 and v["indistinguishable"] == 0
    assert v["distinct"] == v["prefix"] == len(set(v["positive"])) == 212
    assert len({v["hand"][i] for i in v["positive"]}) == v["hardHands"] == 60
    assert set(data["tests"]) == {
        "greenPlus",
        "greenMinus",
        "references",
        "rimFlash",
        "sameEnd",
    }

    def pairs(d):
        assert d["pairs"] == 212 and 0 <= d["ordered"] + d["ties"] <= 212
        assert abs(d["gap"]) <= 1 + 2e-6 and abs(d["median"]) <= 1 + 2e-6
        assert (
            0 <= d["explicit"] <= d["eventsHigh"] <= 212
            and 0 <= d["controlsHigh"] <= 212
        )
        assert 0 <= d["brier"] <= 1 and 0 <= d["meanHalt"] <= 1

    def quality(row, n, m):
        z = row["primary"]
        assert 0 <= z["hits"] <= n and 0 <= z["slowHits"] <= z["hits"]
        assert (
            0 <= z["brier"] <= 1 and 0 <= z["haltBrier"] <= 1 and 0 <= z["wrong99"] <= m
        )
        assert 0 <= z["mae"] <= 10 and 0 <= z["slowMAE"] <= 10
        assert z["wrong99"] <= row["threshold"]["controls"] <= m
        assert (
            0
            <= row["threshold"]["correct"]
            <= min(z["hits"], row["threshold"]["events"])
        )
        pairs(row["pairs"])

    def transitions(row, reference, general, n, m):
        assert 0 <= row["controls"] <= m and 0 <= row["correct"] <= row["events"] <= n
        for key, comparison in (("base", reference), ("general", general)):
            for field in ("events", "controls", "correct"):
                d = row[key][field]
                assert all(isinstance(q, int) and q >= 0 for q in d.values())
                assert d["shared"] + d["added"] == row[field]
                assert d["shared"] + d["removed"] == comparison[field]

    for tag, study in [("actual", data["actual"]), *data["tests"].items()]:
        n, m = (862, 1053) if tag == "actual" else (212, 212)
        reference = study["reference"]["threshold"]
        general = study["rows"][0]["threshold"]
        quality(study["reference"], n, m)
        transitions(reference, reference, general, n, m)
        assert len(study["rows"]) == 4
        for j, z in enumerate(study["rows"]):
            assert (
                z["family"] == j
                and 0 <= z["meanDateChange"] <= 10
                and 0 <= z["lateBrier"] <= 1
            )
            quality(z, n, m)
            pairs(z["late"])
            transitions(z["threshold"], reference, general, n, m)
            transitions(z["veto"], reference, general, n, m)
            assert all(item["added"] == 0 for item in z["veto"]["base"].values())
            if tag != "actual":
                assert z["threshold"]["controls"] == z["pairs"]["controlsHigh"]
                assert z["threshold"]["events"] == z["pairs"]["eventsHigh"]
                assert math.isclose(
                    z["primary"]["brier"], z["pairs"]["brier"], abs_tol=1e-9
                )
            if tag == "sameEnd":
                assert z["pairs"]["ties"] == z["late"]["ties"] == 212

    for code, coef in {
        "hard": [-0.5, 0.5, -0.5, 0.5],
        "light": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "both": [-1, 0, 0, 1],
    }.items():
        for stage, source in [("blend", "pairs"), ("late", "late")]:
            for metric in ("gap", "brier", "ordered"):
                mid, lo, hi = data["contrasts"][code][stage + "_" + metric]
                assert math.isfinite(lo) and math.isfinite(hi) and lo <= hi
                expected = sum(
                    k * row[source][metric]
                    for k, row in zip(coef, data["actual"]["rows"])
                )
                if metric == "ordered":
                    expected /= 212
                assert math.isclose(expected, mid, abs_tol=1e-8)


def verify_backbones(cards):
    import zipfile

    for seed in (0, 1):
        states = []
        tail = []
        for j in range(seed, 8, 2):
            with zipfile.ZipFile(HERE / f"pesos/{j}.npz") as archive:
                base = {}
                extra = {}
                for name in sorted(archive.namelist()):
                    if name.startswith("sensitivity."):
                        continue
                    part = extra if name.startswith("verifier.") else base
                    part[name] = hashlib.sha256(archive.read(name)).hexdigest()
                assert (
                    "date.2.weight.npy" in base
                    and "verifier.output.2.weight.npy" in extra
                )
                states.append(base)
                tail.append(extra)
            assert cards[j]["selected"] == cards[seed]["selected"]
        assert all(z == states[0] for z in states)
        assert len({tuple(z.values()) for z in tail}) == 4


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 265 and info["maxTasks"] == 4 and info["maxRetries"] == 0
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
        "program": sha("entrenar265.py"),
        "model": sha("../train265.py"),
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
    assert math.isclose(info["usdPrior"], 28.090978850246206)
    assert info["plan"] < 3 and info["usdPrior"] + 3 < 100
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
        assert card["parameters"] == 375774
        assert card["hard"] == (i // 2 in (1, 3))
        assert card["artifacts"] == (i >= 4)
        assert card["initializationSeed"] == 2160073 + i % 2
        assert card["perturbationSeed"] == 258107 + i % 2
        assert (
            card["contrastSeed"] == 265023 + i % 2
            and card["artifactSeed"] == 265042 + i % 2
        )
        assert (
            card["contrastPairs"] == 12 * card["steps"] and card["identicalPool"] == 593
        )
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
    verify_scores(cards, matrix["input"])
    verify_backbones(cards)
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
