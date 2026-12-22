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
    assert data["input"] == digest
    assert data["source"] == sha("estres.py")
    assert data["inference"] == sha("../inferir270.py")
    assert data["weights"] == [z["sha256"] for z in cards]
    assert data["seed"] == 270071 and data["bootstrap"] == 4096
    rows = data["scores"]
    assert len(rows) == 4
    for j, row in enumerate(rows):
        assert row["family"] == j
        clock = row["clock"]
        assert (
            0
            <= clock["correct"]
            <= min(clock["events"], clock["hits"])
            <= max(clock["events"], clock["hits"])
            <= 862
        )
        assert 0 <= clock["controls99"] <= clock["controls"] <= 1053
        assert (
            0 <= clock["nearHigh"] <= min(clock["near"], clock["controls"])
            and clock["near"] == 417
        )
        assert 0 <= clock["ordered"] <= 480 and 0 <= clock["slowHits"] <= min(
            clock["hits"], 478
        )
        assert 0 <= clock["mae"] <= 10 and 0 <= clock["slowMAE"] <= 10
        assert 0 <= clock["brier"] <= 1 and 0 <= clock["haltBrier"] <= 1
        for key in ("events", "correct", "controls"):
            counts = clock["transition"][key]
            assert all(isinstance(q, int) and q >= 0 for q in counts.values())
            assert counts["shared"] + counts["added"] == clock[key]
            assert counts["shared"] + counts["removed"] == rows[0]["clock"][key]
            if j == 0:
                assert counts["added"] == counts["removed"] == 0
        for group, n in [
            ("all", 1819 * 38),
            ("edge", 9562),
            ("tail", 1819 * 5),
            ("early", 1819 * 12),
        ]:
            c = row["curve"][group]
            assert c["n"] == n and abs(c["bias"]) <= c["mae"] + 1e-8
            assert (
                0 <= c["brier"] <= 1
                and 0 <= c["coverage"] <= 1
                and c["sd"] > 0
                and math.isfinite(c["logscore"])
            )
        w = row["twins"]
        assert w["hands"] == 96 and 0 <= w["ordered"] <= 384 and 0 <= w["hits"] <= 384
        assert 0 <= w["average"]["coverage"] <= 1 and 0 <= w["average"]["mae"] <= 10
        for name, n in [("date", 192), ("state", 384), ("tail", 384)]:
            q = w[name]
            assert (
                q["n"] == n
                and 0 <= q["shared"] <= n
                and math.isclose(q["observed"], q["shared"] / n)
            )
            assert all(
                0 <= q[key] <= 1 for key in ("mean", "brier", "constant", "independent")
            )
            assert math.isclose(
                q["constant"], q["observed"] * (1 - q["observed"]), abs_tol=1e-9
            )
            assert math.isclose(w["average"][name + "Risk"], q["brier"], abs_tol=1e-9)
            assert q["auc"] is None or 0 <= q["auc"] <= 1
            bins = q["quartiles"]
            assert [z["n"] for z in bins] == [n // 2] * 4
            means = [z["mean"] for z in bins]
            assert means == sorted(means)
            for key in ("mean", "observed"):
                assert math.isclose(sum(z[key] for z in bins) / 4, q[key], abs_tol=1e-9)
    for key, coef in {
        "temporal": [-0.5, 0.5, -0.5, 0.5],
        "consistency": [-0.5, -0.5, 0.5, 0.5],
        "interaction": [1, -1, -1, 1],
        "combined": [-1, 0, 0, 1],
    }.items():
        block = data["effects"][key]
        assert block.keys() == rows[0]["twins"]["average"].keys()
        for metric, (mid, lo, hi) in block.items():
            expected = sum(
                weight * row["twins"]["average"][metric]
                for weight, row in zip(coef, rows)
            )
            assert (
                math.isclose(expected, mid, abs_tol=1e-9)
                and math.isfinite(lo)
                and math.isfinite(hi)
                and lo <= hi
            )


def verify_agreement():
    agreement = read("Acuerdo.json")
    assert agreement["source"] == sha("acuerdo270.py") and agreement["scores"] == sha(
        "Estres.json"
    )
    shares = agreement["strong"]
    rows = read("Estres.json")["scores"]
    assert 0 <= shares["controls"] <= min(r["clock"]["controls"] for r in rows)
    assert (
        0
        <= shares["sharedDates"]
        <= shares["events"]
        <= min(r["clock"]["events"] for r in rows)
    )
    for key, expected in [
        ("date", 862),
        ("dateSlow", 478),
        ("decision", 1915),
        ("tail", 1819),
        ("dateClose", None),
        ("dateCloseSlow", None),
    ]:
        row = agreement[key]
        if expected is not None:
            assert row["n"] == expected
        assert 0 <= row["shared"] <= row["n"]
        assert 0 <= row["meanScore"] <= 1
        assert row["auc"] is None or 0 <= row["auc"] <= 1
        assert math.isclose(row["rate"], row["shared"] / row["n"])
    for subset, population in [
        ("dateClose", "date"),
        ("dateCloseSlow", "dateSlow"),
        ("dateCloseSlow", "dateClose"),
    ]:
        assert agreement[subset]["n"] <= agreement[population]["n"]
        assert agreement[subset]["shared"] <= agreement[population]["shared"]


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 270 and info["maxTasks"] == 4 and info["maxRetries"] == 0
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
        "program": sha("entrenar270.py"),
        "model": sha("../train270.py"),
        "input": read("matrices.json")["input"],
    }
    # Manifiesto de 270 fijado antes de entrenar esta serie.
    assert (
        sha("matrices.json")
        == "e350e103dc8bd632d9582659cd825deeed15113429053db134da39f2da5ed08c"
    )
    matrix = read("matrices.json")
    assert matrix["source"] == sha("preparar270.py")
    assert set(matrix["cohorts"]) == {"125", "131", "137", "143"}
    assert (
        matrix["labels"]["entrena"]["twins"] == 1144
        and matrix["labels"]["verifica"]["twins"] == 384
    )
    assert (
        matrix["labels"]["entrena"]["different"] == 2141
        and matrix["labels"]["verifica"]["different"] == 633
    )
    assert (
        matrix["previous"]
        == "7372b402c1317f3dfbe1ad58299b88b830a1f5dae53d24203c1c437a3db76d99"
    )
    assert (
        matrix["hashes"]["entrena_x"]
        == "c5698a548d7cde2fc88b32564223397ea5780346775e2d8bd63080579db48885"
    )
    assert (
        matrix["hashes"]["verifica_x"]
        == "acf071568b156008d427df655db5742a795548f43db2cde4d05f8b5eef451cbe"
    )
    assert math.isclose(info["usdPrior"], 28.616443922942207)
    assert info["plan"] < 4 and info["usdPrior"] + 4 < 100
    for group, n, events, halt, curves, pairs in [
        ("entrena", 5709, 2570, 1844, 5423, 1432),
        ("verifica", 1915, 862, 589, 1819, 480),
    ]:
        assert matrix["shapes"][group + "_x"] == [n, 38, 92]
        assert matrix["shapes"][group + "_label"] == [n, 45]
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
        assert card["parameters"] == 394302
        assert card["temporal"] == (i // 2 in (1, 3))
        assert card["consistency"] == (i >= 4)
        assert card["initializationSeed"] == 2160073 + i % 2
        assert card["perturbationSeed"] == 258107 + i % 2
        assert card["twinSeed"] == 270151 + i % 2 and card["positiveTwins"] == 1144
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
    verify_agreement()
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
    assert info["usdWithWait"] < 4 and info["usdWithWaitFrom77"] < 100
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
