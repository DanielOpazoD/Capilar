"""Verificar el sello adicional y las dos series de manos nuevas por separado."""

import csv, json, sys
from hashlib import sha256
from datos483 import HERE, WORK
from evaluar484 import apply, label
from metricas484 import stats, mark, band, PRIOR, partition, bootstrap, report, decision
from revision484 import revised

SEAL = HERE / "SelloRevision484.sha256"
FILES = "DecisionRevision484.md Sello484.json revision484.py verificar484.py repeticion484.py".split()


def digest():
    return "".join(
        f"{sha256((HERE / k).read_bytes()).hexdigest()}  {k}\n" for k in FILES
    )


def seal():
    if not __debug__ or SEAL.read_text() != digest():
        raise ValueError("Sello de revisión inválido")


def independent(tag):
    from lector484 import verify

    if tag == "repeticion":
        from repeticion484 import banco484
    else:
        from extension484 import banco484
    seal()
    verify()
    banco484.verify_identity()
    rows = json.loads((WORK / f"features{tag}.json").read_text())
    for r, m in zip(rows, banco484.read(tag), strict=True):
        assert r["tag"] == tag and all(
            r[k] == m[k]
            for k in ("case", "seed", "key", "sha", "crf", "pair", "start", "T")
        )
        apply(r)
        r["484R"], r["revision"] = revised(r)
    assert len(rows) == 288
    dest = "Extra" if tag == "extra" else "Repeticion"
    (HERE / f"{dest}484.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows)
    )
    if tag == "extra":
        from evaluar484 import save_files

        save_files(rows, True)
    else:
        (HERE / "ResultadosRepeticion484.json").write_text(
            json.dumps(report(rows), ensure_ascii=False, indent=2, allow_nan=False)
            + "\n"
        )


def check(rows):
    seen = {}
    for r in rows:
        saved = {k: r[k] for k in ("484", "484S", "reason")}
        apply(r)
        assert saved == {k: r[k] for k in saved}
        v, why = revised(r)
        if r["tag"] in ("extra", "repeticion"):
            assert (v, why) == (r["484R"], r["revision"])
        r["484R"], r["revision"] = v, why
        state = [label(r[k]) for k in (*PRIOR, "484", "484S", "484R")]
        assert seen.setdefault(r["sha"], state) == state


def summary(rows):
    tags = sorted({r["tag"] for r in rows})
    methods = ("460", "472R", "478R", "484", "484S", "484R")
    parts = partition(rows)
    d = {k: {m: stats(v, m, "478R") for m in methods} for k, v in parts.items()}
    d["hands"] = len({r["seed"] for r in rows})
    d["distinct"] = len({r["sha"] for r in rows})
    d["safety"] = {m: {q: stats(rows, m, q) for q in PRIOR} for m in ("484", "484R")}
    d["intervals"] = {
        m: {k: bootstrap(parts[k], m) for k in ("total", "banda")}
        for m in ("484", "484R")
    }
    d["criteria"] = {}
    for method in ("484", "484R"):
        view = {
            k: dict(d[k], **{"484": d[k][method]})
            for k in ["banda", "total", "safety"] + [t + "Banda" for t in tags]
        }
        rules, passed = decision(view, tags)
        d["criteria"][method] = dict(rules=rules, passed=passed)
    return d


def export(sets):
    methods = ["460", "472R", "478R", "484", "484S", "484R"]
    keys = "tag seed key sha case crf glove neighbor motion T limit".split()
    with (HERE / "Seguimiento484.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            keys
            + ["banda"]
            + [k + m for m in methods for k in ("T", "FP", "Lado", "Error", "Util")]
            + ["motivo484", "motivo484R"]
        )
        for rows in sets:
            for r in rows:
                cols = []
                for m in methods:
                    a = mark(r, r[m])
                    cols.extend(
                        [
                            label(r[m]),
                            a["fp"],
                            a["wrong"],
                            a.get("error", ""),
                            a["useful"],
                        ]
                    )
                w.writerow(
                    [r[k] for k in keys]
                    + [int(band(r))]
                    + cols
                    + [r["reason"], r["revision"]]
                )


def compute():
    seal()
    out = {}
    parts = []
    for labelName, file in [
        ("retrospectiva", "Evaluacion"),
        ("extra", "Extra"),
        ("repeticion", "Repeticion"),
    ]:
        p = HERE / f"{file}484.jsonl"
        if not p.exists():
            continue
        rows = list(map(json.loads, p.read_text().splitlines()))
        check(rows)
        assert all(
            len(set(r[k] for r in rows) & set(r[k] for prev in parts for r in prev))
            == 0
            for k in ("seed", "sha", "key")
        )
        parts.append(rows)
        out[labelName] = summary(rows)
    if len(parts) == 3:
        out["conjunto"] = summary(parts[1] + parts[2])
        out["promoverR"] = all(
            out[k]["criteria"]["484R"]["passed"] for k in ("extra", "repeticion")
        )
        export(parts)
    (HERE / "Verificacion484.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    for labelName, d in out.items():
        if not isinstance(d, dict):
            continue
        for key in ["banda", "total"]:
            print(
                labelName,
                key,
                [
                    (
                        m,
                        *[
                            round(d[key][m][k] or 0, 3)
                            for k in (
                                "point",
                                "hit",
                                "mae",
                                "correctLong",
                                "claims",
                                "fp",
                                "wrong",
                                "useful",
                                "new_fp",
                                "new_wrong",
                            )
                        ],
                    )
                    for m in ("478R", "484", "484R")
                ],
            )


if __name__ == "__main__":
    if "--sellar" in sys.argv:
        from lector484 import verify

        verify()
        with SEAL.open("x") as f:
            f.write(digest())
    else:
        if len(sys.argv) > 1:
            independent(sys.argv[1])
        compute()
