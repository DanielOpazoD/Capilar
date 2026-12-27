"""Separar el efecto de la corroboración del de cambiar la hora del cruce."""

from verificar161 import ROOT, read, suffix, methods, score
import json, sys


def explain():
    allrows = sum([read(f"Lecturas{tag}.json") for tag in suffix.values()], [])
    failures = [r for r in allrows if score(r, r["event"])["fp"]]
    paired = []
    for r in failures:
        assert r["arm"] in ("prueba", "testigo") and r["slot"] == 9
        src = (
            ROOT.parents[1]
            / "build/ciclos156/161"
            / r["arm"]
            / (str(r["seed"]) + ".json")
        )
        rows = json.loads(src.read_text())
        for j in (3, 8, 9):
            sample = rows[j]
            paired.append(
                {
                    k: sample[k]
                    for k in (
                        "key",
                        "seed",
                        "case",
                        "mode",
                        "ceiling",
                        "soft",
                        "condition",
                        "artifactStart82",
                        "artifactDuration82",
                        "artifactStrength82",
                    )
                }
            )
    (ROOT / "r161/ParejasFalsos.json").write_text(json.dumps(paired, indent=1) + "\n")


def inspect():
    allrows = sum([read(f"Lecturas{tag}.json") for tag in suffix.values()], [])
    by = {r["key"]: r for r in allrows}
    logged = read("ParejasFalsos.json")
    failures = {r["key"] for r in allrows if score(r, r["event"])["fp"]}
    assert failures == {r["key"] for r in logged if r["mode"] == "optico"}
    assert len(logged) == 3 * len(failures)
    changes = []
    for r in allrows:
        if score(r, r["event"])["hit"] == score(r, r["prior154"])["hit"]:
            continue
        changes.append(
            {
                k: r[k]
                for k in ("key", "seed", "slot", "T", "event", "prior154", "reason")
            }
        )
    records = []
    for sample in logged:
        r = by[sample["key"]]
        assert sample["seed"] == r["seed"] and r["T"] is None
        assert sample["ceiling"] > 0.1
        records.append(
            dict(
                slot=r["slot"],
                mode=r["mode"],
                key=r["key"],
                atMost=1 - sample["ceiling"],
                confirmedBy=[m for m in methods if r[m]],
                margin148=r["diagnostic"]["margin148"],
                terminal=r["diagnostic"]["terminal"],
                duration=r["event"]["t90"] if r["event"] else None,
            )
        )
    return dict(changes=changes, controls=records)


if __name__ == "__main__":
    if "--extraer" in sys.argv:
        explain()
    (ROOT / "r161/Incidentes.json").write_text(
        json.dumps(inspect(), indent=1, ensure_ascii=False) + "\n"
    )
