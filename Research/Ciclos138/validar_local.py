"""Auditar la relectura desde MP4 y la sensibilidad al motor de seguimiento."""

import json
from verificar143 import OUT, read, suffix


def check():
    table = {}
    for bank, tag in suffix.items():
        for r in read(f"Lecturas{tag}.json"):
            table[r["key"]] = (bank, r)
    assert len(table) == 1920
    summary = {}
    for source in (
        "RelecturaMixta",
        "RelecturaCPU",
        "Relectura",
        "Individual",
        "ArchivosCPU",
    ):
        path = OUT / (source + ".json")
        data = read(path.name)
        keys = {d["key"] for d in data}
        assert len(keys) == len(data)
        if source in ["Individual", "ArchivosCPU"]:
            assert keys == set(table)
        else:
            assert keys == {d["key"] for d in read("Relectura.json")}
        added = lost = changed = added_false = lost_false = 0
        times = []
        drift = []
        for d in data:
            k, r = table[d["key"]]
            if "bank" in d:
                assert d["bank"] == k
            before = bool(r["event"])
            after = d.get("emitted", before != bool(d.get("different")))
            if "different" in d:
                assert bool(d["different"]) == (before != after)
            if before != after:
                changed += 1
                drift.append(d["key"])
                added += int(after)
                lost += int(before)
                if r["T"] is None:
                    added_false += int(after)
                    lost_false += int(before)
            if before and after:
                times.append(d["maxAbs"])
        result = dict(
            videos=len(data),
            changed=changed,
            added=added,
            lost=lost,
            addedOnControls=added_false,
            lostOnControls=lost_false,
            common=len(times),
            maxSeconds=max(times, default=0),
            differByAtLeast100us=sum(t >= 1e-4 for t in times),
            keys=drift,
        )
        if source in ("Relectura", "Individual"):
            assert changed == 0 and result["maxSeconds"] < 1e-4
        if source in ("Individual", "ArchivosCPU"):
            near = {}
            hits = 0
            for d in data:
                _, r = table[d["key"]]
                if not r["event"] or r["T"] is None:
                    continue
                error = abs(r["event"]["t90"] - r["T"])
                hits += error < 0.5
                if abs(error - 0.5) <= d["maxAbs"] + 1e-6:
                    near[d["key"]] = d
            checks = read("LimiteCPU.json") if source == "ArchivosCPU" else []
            assert len(near) == len(checks)
            for q in checks:
                d = near.pop(q["key"])
                bank, r = table[q["key"]]
                assert bank == q["bank"] and r["T"] == q["target"]
                assert abs(q["batch"] - r["event"]["t90"]) < 1e-9
                assert abs(q["cpu"] - q["batch"]) <= d["maxAbs"] + 1e-6
                hits += int(abs(q["cpu"] - q["target"]) < 0.5)
                hits -= int(abs(q["batch"] - q["target"]) < 0.5)
            assert not near
            if changed == 0:
                result["hits"] = hits
        print(source, {k: v for k, v in result.items() if k != "keys"})
        summary[source] = result
    (OUT / "Reproducibilidad.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    check()
