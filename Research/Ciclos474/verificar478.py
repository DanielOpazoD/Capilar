"""Comparación retrospectiva y verificación separada en la extensión sin mezclar las manos."""

import csv, json, sys
from hashlib import sha256
from datos476 import HERE
from metricas478 import stats, PRIOR, mark, partition
import numpy as np
from politica478 import reader
from revision478 import revised


def seal():
    for line in (HERE / "SelloRevision478.sha256").read_text().splitlines():
        digest, file = line.split()
        if digest != sha256((HERE / file).read_bytes()).hexdigest():
            raise ValueError(file)


def measure():
    from evaluar442 import worker_init
    from extension478 import banco478, TAG
    from combinar477 import run
    from lector478 import verify

    worker_init()
    verify()
    banco478.verify_identity()
    rows = run(TAG)
    for r in rows:
        r["478"], r["reason"] = reader(r)
        r["478R"], r["revision"] = revised(r)
    (HERE / "Extra478.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )


def read(name):
    return list(map(json.loads, (HERE / name).read_text().splitlines()))


def report(rows, extra):
    d = {
        k: {m: stats(g, m) for m in (*PRIOR, "478", "478R")}
        for k, g in partition(rows).items()
        if g
    }
    d["safety"] = {m: stats(rows, "478R", m) for m in PRIOR}
    if extra:
        keys = ["correctLong", "claims", "hit", "useful", "fp", "wrong", "point"]
        mat = []
        for seed in sorted(set(r["seed"] for r in rows)):
            group = [r for r in rows if r["seed"] == seed]
            pair = [stats(group, m) for m in ["478R", "472R"]]
            mat.append([[v[k] for k in keys] for v in pair])
        totals = np.array(mat)[
            np.random.default_rng(478).integers(len(mat), size=(10000, len(mat)))
        ].sum(1)
        d["intervals"] = dict(
            zip(
                keys,
                np.percentile(
                    totals[:, 0] - totals[:, 1], [2.5, 97.5], axis=0
                ).T.tolist(),
            )
        )
        nz = totals[:, :, 1].min(1) > 0
        rates = totals[nz, :, 0] / totals[nz, :, 1]
        d["intervals"]["ppv"] = (
            np.percentile(rates[:, 0] - rates[:, 1], [2.5, 97.5]).tolist()
            if len(rates)
            else None
        )
        d["intervals"]["validPPV"] = int(nz.sum())
    return d


def export(rows):
    def show(v):
        if v is None:
            return ""
        return ">=8" if v["side"] == 1 else round(v["t"], 6)

    with (HERE / "Comparacion478.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        fields = [
            "tag",
            "key",
            "seed",
            "crf",
            "motion",
            "glove",
            "neighbor",
            "case",
            "T",
            "limit",
        ]
        methods = ("460", "472R", "478", "478R")
        w.writerow(
            fields
            + [
                a + k
                for k in methods
                for a in ["T", "FP", "Lado", "Prolongado", "Acierto", "Error"]
            ]
            + ["motivo478", "motivo478R"]
        )
        for r in rows:
            line = [r[k] for k in fields]
            for k in methods:
                a = mark(r, r[k])
                line.extend(
                    [
                        show(r[k]),
                        a["fp"],
                        a["wrong"],
                        a["correctLong"],
                        a["hit"],
                        a.get("error", ""),
                    ]
                )
            w.writerow(line + [r["reason"], r["revision"]])


def ok(d):
    a = d["total"]["478R"]
    for k in ["460", "472R"]:
        b = d["total"][k]
        if not (
            a["correctLong"] > b["correctLong"]
            and a["ppv"]
            and a["ppv"] >= (b["ppv"] or 0)
            and a["hit"] >= b["hit"]
            and a["point"] >= b["point"]
            and a["mae"] is not None
            and b["mae"] is not None
            and a["mae"] <= b["mae"]
        ):
            return False
    return all(not (v["new_fp"] or v["new_wrong"]) for v in d["safety"].values())


def main():
    seal()
    if "--medir" in sys.argv:
        measure()
    primary = read("Evaluacion478.jsonl")
    extra = read("Extra478.jsonl")
    assert len(extra) == 216 and len(set(r["seed"] for r in extra)) == 24
    assert not set(r["sha"] for r in extra) & set(r["sha"] for r in primary)
    assert len({r["seed"] for r in primary + extra}) == 72
    for r in primary:
        r["478R"], r["revision"] = revised(r)
    seen = {}
    for r in primary + extra:
        assert reader(r) == (r["478"], r["reason"])
        assert revised(r) == (r["478R"], r["revision"])
        assert seen.setdefault(r["sha"], r["478R"]) == r["478R"]
    export(primary + extra)
    d = {"retrospectiva": report(primary, False), "extra": report(extra, True)}
    for k, x in d.items():
        print(k)
        for m, v in x["total"].items():
            print(
                m,
                *(
                    v[a]
                    for a in [
                        "correctLong",
                        "prolonged",
                        "claims",
                        "fp",
                        "wrong",
                        "point",
                        "hit",
                        "mae",
                    ]
                ),
            )
        print(
            "incidentes",
            [(m, v["new_fp"], v["new_wrong"]) for m, v in x["safety"].items()],
        )
    d["passesExtra"] = ok(d["extra"])
    (HERE / "Verificacion478.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
