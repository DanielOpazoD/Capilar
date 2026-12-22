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
    assert data["inference"] == sha("../inferir282.py")
    assert data["weights"] == [z["sha256"] for z in cards]
    assert data["seed"] == 282071 and data["bootstrap"] == 4096
    assert data["baseline"] == sha("Referencia.json")
    old = read("Referencia.json")
    assert old["source"] == sha("referencia.py") and old["input"] == digest
    assert len(old["weights"]) == 4
    for j, totals in enumerate([(7, 343, 232), (14, 326, 221)]):
        row = old["reference"][j]
        assert row["family"] == j
        for key, n in zip(("controls", "events", "correct"), totals):
            mask = bytes.fromhex(row["masks"][key])
            assert len(mask) == 240 and not (mask[-1] & 31)
            assert sum(bin(x).count("1") for x in mask) == n == row["clock"][key]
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
            diff = clock["original"][key]
            assert all(isinstance(q, int) and q >= 0 for q in diff.values())
            assert diff["shared"] + diff["added"] == clock[key]
            reference = old["reference"][0]["clock"][key]
            assert diff["shared"] + diff["removed"] == reference
            counts = clock["transition"][key]
            assert all(isinstance(q, int) and q >= 0 for q in counts.values())
            assert counts["shared"] + counts["added"] == clock[key]
            assert counts["shared"] + counts["removed"] == rows[0]["clock"][key]
            if j == 0:
                assert counts["added"] == counts["removed"] == 0
        for group, n in [
            ("all", 1819 * 38),
            ("edge", 9562),
            ("band", 31079),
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
        sep = row["separation"]
        assert 0 <= sep["markerPrefixError"] < 2e-6
        for key, windows, pairs in [
            ("before", 10772, 480),
            ("hidden", 65, 43),
            ("active", 7403, 480),
            ("firstSecond", 1920, 480),
            ("difficult", 2851, 238),
        ]:
            r = sep[key]
            assert r["windows"] == windows and r["pairs"] == pairs
            assert r["mae"] + 1e-8 >= abs(r["actual"] - r["predicted"])
            assert 0 <= r["ordered"] <= 1 and abs(r["reachedGap"]) <= 1
            if key != "before":
                assert r["actual"] > 0 and math.isclose(
                    r["predicted"] / r["actual"], r["recovered"], abs_tol=1e-8
                )
            else:
                assert r["recovered"] is None and abs(r["actual"]) <= 1e-5
            if key == "hidden":
                assert abs(r["reachedGap"]) < 2e-6
        for key, n, total in [
            ("reached", 1915 * 38, 13296),
            ("recent", 1915 * 38, 3398),
            ("stable", 1819 * 38, 11310),
        ]:
            q = row["markers"][key]
            assert q["n"] == n and q["positive"] == total
            assert 0 <= q["mean"] <= 1 and 0 <= q["brier"] <= 1
            assert 0 <= q["timeOnly"] <= 0.25
            assert q["brier"] + 1e-7 >= (q["mean"] - total / n) ** 2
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
        "midpoint": [-0.5, 0.5, -0.5, 0.5],
        "absolute": [-0.5, -0.5, 0.5, 0.5],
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


def verify_components():
    parts = read("Partes.json")
    assert parts["source"] == sha("descomponer.py")
    assert parts["scores"] == sha("Estres.json")
    assert parts["input"] == read("matrices.json")["input"]
    rows = read("Estres.json")["scores"]
    assert len(parts["results"]) == len(rows)
    for expected, row in zip(rows, parts["results"]):
        assert row["family"] == expected["family"]
        for key in ("before", "active", "difficult"):
            d = row[key]
            metrics = expected["separation"][key]
            assert d["windows"] == metrics["windows"]
            assert math.isclose(d["total"], d["common"] + d["differential"])
            assert math.isclose(d["sharedPart"] * d["total"], d["common"])
            assert 0 <= d["sharedPart"] <= 1
            assert d["meanShift"] ** 2 <= d["common"] + 1e-10
            assert (metrics["mae"] / 2) ** 2 <= d["differential"] + 1e-10


def verify_seeds():
    split = read("Semillas.json")
    assert split["source"] == sha("semillas.py")
    assert split["scores"] == sha("Estres.json")
    assert split["input"] == read("matrices.json")["input"]
    paired = read("Partes.json")["results"]
    combined = read("Estres.json")["scores"]
    assert len(split["results"]) == 4
    for j, row in enumerate(split["results"]):
        assert row["family"] == j
        counts = dict(level=31079, common=7403, differential=7403, brier=1915)
        for k, n in counts.items():
            d = row[k]
            assert d["n"] == n and len(d["seeds"]) == 2
            assert all(math.isfinite(v) and v >= 0 for v in d["seeds"])
            assert d["reduction"] >= 0 and d["ensemble"] >= 0
            assert math.isclose(
                sum(d["seeds"]) / 2, d["ensemble"] + d["reduction"], abs_tol=1e-12
            )
            if k in ("common", "differential"):
                assert math.isclose(d["ensemble"], paired[j]["active"][k], abs_tol=1e-12)
            if k == "brier":
                assert math.isclose(d["ensemble"], combined[j]["clock"][k], abs_tol=1e-12)
            if k == "level":
                assert d["ensemble"] + 1e-9 >= combined[j]["curve"]["band"]["mae"] ** 2
        for key, n in [("hits", 862), ("slowHits", 478), ("alarms", 1053)]:
            assert len(row[key]) == 2 and all(0 <= a <= n for a in row[key])
        assert all(a <= b for a, b in zip(row["slowHits"], row["hits"]))


def verify():
    info = read("Nube.json")
    cards = read("Entrenamiento.json")
    cpu = read("CPU.json")["results"]
    assert len(cards) == len(cpu) == info["networks"] == 8
    assert info["cycle"] == 282 and info["maxTasks"] == 4 and info["maxRetries"] == 0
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
        "program": sha("entrenar282.py"),
        "model": sha("../train282.py"),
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
    assert math.isclose(info["usdPrior"], 29.67961389667234)
    assert info["plan"] < 5 and info["usdPrior"] + 5 < 100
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
        assert card["parameters"] == 412505
        assert not card["temporal"] and card["consistency"]
        assert card["contrast"] and not card["evidence"]
        assert card["midpoint"] == (i // 2 in (1, 3))
        assert card["absolute"] == (i >= 4)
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
    verify_components()
    verify_seeds()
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
