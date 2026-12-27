"""Datos que se usaron para tomar decisiones, nunca para estimar generalización."""

from hashlib import sha256
import json
from rutas502 import HERE, WORK
from metricas502 import discriminate, overview, target
from politica502 import decide, OMIT


def audit():
    cards = []
    cloud = json.loads((HERE / "nube/Nube.json").read_text())
    matrix = json.loads((HERE / "nube/matrices.json").read_text())
    assert matrix["input"] == cloud["sources"]["input"] and cloud["verified"]
    for name, path in [("model", "train500.py"), ("program", "nube/entrenar500.py")]:
        assert sha256((HERE / path).read_bytes()).hexdigest() == cloud["sources"][name]
    for i in range(16):
        file = HERE / f"nube/pesos/color{i}.npz"
        v = json.loads(file.with_suffix(".json").read_text())
        assert v["sha256"] == sha256(file.read_bytes()).hexdigest()
        assert (v["arm"], v["fold"]) == divmod(i, 4) and v["gpu"] == "NVIDIA L4"
        assert all(v[k] == w for k, w in cloud["sources"].items())
        cards.append(v)
    assert len({(v["group"], v["worker"]) for v in cards}) == 4
    assert sum(v["batch"] * v["steps"] for v in cards) == cloud["presentations"]
    return matrix


def main():
    card = audit()
    rows = json.loads((WORK / "historico.json").read_text())
    historical = set(card["seeds"]["entrena"] + card["seeds"]["verifica"])
    assert len(historical) == 224 and historical == {r["seed"] for r in rows}
    for r, n in zip(
        json.loads((WORK / "basedesarrollo.json").read_text()),
        json.loads((WORK / "reddesarrollo.json").read_text()),
        strict=True,
    ):
        assert 31049000 < r["seed"] <= 31049008 and r["tag"] == "desarrollo"
        r["neural"] = n
        rows.append(r)
    for r in rows:
        decide(r, True)
    result = {}
    for i, group in enumerate(["490", "496", "desarrollo502"]):
        g = [r for r in rows if (r["seed"] - 31041000) // 4000 == i]
        for label, sub in (
            ("Completo", g),
            ("SinDesarrollo", [r for r in g if r["tag"] != "desarrollo"]),
        ):
            if not sub:
                continue
            report = {"scores": discriminate(sub)}
            for name, v in [
                ("total", sub),
                ("objetivo", [r for r in sub if target(r)]),
                ("resto", [r for r in sub if r["T"] and not target(r)]),
            ]:
                report[name] = {}
                for k in ("496", "502", *OMIT, "soloRetraso"):
                    d = overview(v, k)
                    report[name][k] = {
                        j: d[j]
                        for j in "positive control anyPositive useful correctLong wrong new_wrong hit fp new_fp commonMAE".split()
                    }
            result[group + label] = report
    (HERE / "Desarrollo500.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
