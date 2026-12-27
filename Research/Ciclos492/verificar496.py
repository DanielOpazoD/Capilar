"""Revisión secundaria. Examen se usó en el diseño, por eso solo cuenta como desarrollo."""

from hashlib import sha256
from collections import Counter
import csv
import json
from rutas496 import HERE
from lector496 import verify
from evaluar496 import ARCHIVE, label
from revision496 import rescue
from metricas496 import mark, compare, intervals, split, TAGS
from evidencia495 import META


def verify_revision():
    verify(archive=True)
    for line in (HERE / "SelloRevision496.sha256").read_text().splitlines():
        proof, file = line.split()
        if sha256((HERE / file).read_bytes()).hexdigest() != proof:
            raise ValueError("Revisión modificada en " + file)


def build(rows):
    seen = {}
    for r in rows:
        result, reason = rescue({k: v for k, v in r.items() if k not in META})
        assert (result, reason) == rescue(r)
        r.update({"496R": result, "whyR": reason})
        assert not (r["489T"] or r["496"]) or result == r["496"]
        assert seen.setdefault(r["sha"], label(result)) == label(result)
        if result and not r["496"]:
            assert result["at"] == r["origin"] + 9.9 and r["tracked"]
            assert r["opt"] < 0.45 and not r["tissue"]["veto"]
    return rows


def summary(rows):
    parts = split(rows)
    extra = [r for r in rows if r["496R"] and not r["496"]]
    changes = []
    for r in extra:
        m = mark(r, r["496R"])
        changes.append(
            {
                k: r[k]
                for k in ("key", "seed", "tag", "crf", "case", "T", "496R", "whyR")
            }
            | {"flags": dict(m)}
        )
    return dict(
        hands=len({r["seed"] for r in rows}),
        added=changes,
        reasons=dict(Counter(r["whyR"] for r in extra)),
        groups={
            g: {k: compare(parts[g], k, "496") for k in ("478R", "489T", "496", "496R")}
            for g in ("total", "banda", "fuera")
        },
        safety={
            k: compare(rows, "496R", k) for k in ("478R", "484R", "489T", "490", "496")
        },
    )


def main():
    verify_revision()
    rows = build([json.loads(line) for line in ARCHIVE.read_text().splitlines()])
    held = [r for r in rows if r["tag"] != "examen"]
    assert len(held) == 576 and len({r["seed"] for r in held}) == 64
    assert min(r["seed"] for r in held) == 31047001
    out = {t: summary([r for r in rows if r["tag"] == t]) for t in TAGS}
    q = out["confirmacion"] = summary(held)
    q["intervals"] = {k: intervals(held, "496R", k) for k in ("478R", "489T", "496")}
    (HERE / "Revision496.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    with (HERE / "Revision496.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "serie fase mano archivo CRF caso T90 T496 T496R efecto util nuevoFP nuevoLado".split()
        )
        for r in rows:
            a, b = [mark(r, r[t]) for t in ("496", "496R")]
            w.writerow(
                [
                    r["tag"],
                    "ajuste" if r["tag"] == "examen" else "prueba",
                    r["seed"],
                    r["key"],
                    r["crf"],
                    r["case"],
                    r["T"],
                    label(r["496"]),
                    label(r["496R"]),
                    r["whyR"] if r["496R"] != r["496"] else "sin cambio",
                    b["useful"],
                    b["fp"] - a["fp"],
                    b["wrong"] - a["wrong"],
                ]
            )
    print("496R en 64 manos", len(q["added"]), q["reasons"], q["safety"]["496"])


if __name__ == "__main__":
    main()
