"""Laboratorio local para comparar desenlaces y ver qué cambió en cada decisión."""

import json

from metricas442 import HERE, read


def build():
    rows = read()
    paths = json.loads((HERE / "Curvas442.json").read_text())
    pairs = json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]
    twins = {
        p[a]: p[b] for p in pairs for a, b in (("key", "control"), ("control", "key"))
    }
    other = {}
    for p in json.loads((HERE / "Pixeles442b.json").read_text())["interventions"][
        "pairs"
    ]:
        for a, b in [("a", "b"), ("b", "a")]:
            other[p[a]] = [p[b], p["axis"]]
    assert len(other) == 960
    records = []
    for r in rows:
        key = r["key"]
        item = {
            k: r[k]
            for k in (
                "key",
                "seed",
                "case",
                "family",
                "light",
                "crf",
                "decision",
                "tag",
                "T",
                "limit",
            )
        }
        item["glove"] = r["glove"] in ("1", "True")
        item["motion"] = r["motion"] in ("1", "True")
        item["twin"] = twins.get(key)
        item["other"] = other[key]
        for k in ("observed", "recovery", "stall", "visible"):
            item[k] = paths[key][k]
        for k in (
            "cross441",
            "cross438",
            "harm438",
            "gain438",
            "margin438",
            "time441",
            "late438",
        ):
            item[k] = round(float(r[k]), 5)
        for k in ("anterior", "prev430", "prev436r", "final"):
            stats = r["stats"][k]
            item[k] = [
                r[k + "_side"],
                r[k + "_t"],
                int(stats.get("useful", 0)),
                int(stats.get("fp", 0)),
                int(stats.get("under", 0) + stats.get("over", 0)),
            ]
        records.append(item)
    html = (HERE / "informe442.html.in").read_text()
    (HERE / "Capilar442.html").write_text(
        html.replace(
            "__DATA__",
            json.dumps(records, allow_nan=False, separators=(",", ":")).replace(
                "<", "\\u003c"
            ),
        )
    )


if __name__ == "__main__":
    build()
