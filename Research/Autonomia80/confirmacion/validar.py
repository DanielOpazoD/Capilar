"""Confirmación de 80B y auditoría posterior de la muestra inicial."""

import csv, json, sys
import numpy as np
import examen80 as first
from regla import ROOT, HOME, decide, signal, Lector80B
from inferir80 import sha, load, device, predict
from experto80 import accept
from capas80 import appearance
from evaluar61 import score, stats
from previo80 import rows


def write(name, d):
    (ROOT / name).write_text(
        json.dumps(d, indent=1, ensure_ascii=False, allow_nan=False)
    )


def stamp():
    return {
        s: sha(ROOT / s)
        for s in (
            "regla.py",
            "validar.py",
            "Plan.md",
            "Umbral.json",
            "procesar.py",
            "videos80b.py",
            "../Sello.json",
        )
    }


def verify():
    first.verify()
    assert json.loads((ROOT / "Fijado.json").read_text()) == stamp()


def data():
    base = []
    x = []
    for g in ("confirmA", "confirmB"):
        for row in rows(g):
            r = {k: row[k] for k in ("seed", "key", "T", "start", "mode", "glove")}
            with np.load(HOME / "raw" / (r["key"] + ".npz")) as f:
                assert f["digest"].item() == row["sha"]
                e = dict(zip(("t90", "onset", "at"), f["event"].tolist())) or None
                r.update(group=g, old=e, onset=float(f["start"]), idx=None)
                if f["x"].size:
                    r["idx"] = len(x)
                    x.append(f["x"])
            base.append(r)
    assert len(base) == 600 and len({r["key"] for r in base}) == 600
    assert {r["seed"] for r in base} == set(range(3640001, 3640051)) | set(
        range(3641001, 3641051)
    )
    return base, np.stack(x)


def table(rr):
    d = {l: stats([(r, r[l]) for r in rr]) for l in ("79", "80", "80B")}
    d["newfp"] = sum(r["80B"]["fp"] and not r["79"]["fp"] for r in rr)
    d["revised"] = sum(
        bool(r["old"]) and r["79"]["seconds"] != r["80B"]["seconds"] for r in rr
    )
    d["added"] = sum(not r["old"] and r["80B"]["valid"] for r in rr)
    return d


def run(fresh):
    verify()
    if fresh:
        rr, x = data()
        p = predict(load(device()), x)
        name = "Confirmacion"
    else:
        rr, x = first.data()
        p = np.load(HOME / "auditoria.npz")["p"]
        name = "Reanalisis"
    z = signal(p, appearance(x))
    rule = json.loads((ROOT / "Umbral.json").read_text())
    rule80 = json.loads((ROOT.parent / "Politica.json").read_text())
    for r in rr:
        v = None if r["idx"] is None else z[r["idx"]]
        b = decide(r["old"], r["onset"], v, rule)
        a = r["old"] or accept(r["onset"], v, rule80)[0]
        for k, e in zip(("79", "80", "80B"), (r["old"], a, b)):
            r[k] = dict(**score(r, e), at=e and e["at"])
    main = [r for r in rr if not r.get("paired")]
    slow = [r for r in main if (r["T"] or 0) >= 6]
    assert len(main) == 600 and len(slow) == 100

    def ci(items):
        return first.bootstrap([dict(r, **{"80": r["80B"]}) for r in items])

    result = dict(
        total=table(main),
        slow=table(slow),
        all=table(rr),
        ci=ci(main),
        ciSlow=ci(slow),
        fp=[r["key"] for r in rr if r["80B"]["fp"] and not r["79"]["fp"]],
    )
    for g in sorted(set(r["group"] for r in rr)):
        result[g] = table([r for r in rr if r["group"] == g])
    result["pass"] = (
        all(
            first.passes(dict(t, **{"80": t["80B"]}))
            for t in (result["total"], result["slow"])
        )
        and not result["fp"]
    )
    write(name + ".json", result)
    with (ROOT / (name + ".csv")).open("w") as f:
        for i, r in enumerate(rr):
            row = {
                k: r[k] for k in ("seed", "key", "group", "T", "start", "mode", "glove")
            }
            for l in ("79", "80", "80B"):
                row.update({l + "_" + k: v for k, v in r[l].items()})
            if not i:
                w = csv.DictWriter(f, fieldnames=list(row))
                w.writeheader()
            w.writerow(row)
    for k in ("total", "slow"):
        print(name, k, result[k]["79"], result[k]["80B"])
    print("newFP", result["fp"], flush=True)


def audit():
    reader = Lector80B()
    results = []
    for r in csv.DictReader((ROOT / "Confirmacion.csv").open()):
        if not (r["80B_seconds"] or r["80_seconds"]):
            continue
        e = reader.analizar(HOME / r["group"] / "clips" / (r["key"] + ".mp4"))
        assert bool(e) == bool(r["80B_seconds"])
        if e:
            assert (
                abs(e["t90"] - float(r["80B_seconds"])) <= 1 / 30
                and abs(e["at"] - float(r["80B_at"])) <= 1 / 30
            )
        results.append(dict(key=r["key"], event=e))
    write("Revision.json", results)


if __name__ == "__main__":
    if "--fijar" in sys.argv:
        assert not (ROOT / "Fijado.json").exists()
        write("Fijado.json", stamp())
    elif "--reanalizar" in sys.argv:
        run(False)
    elif "--releer" in sys.argv:
        audit()
    else:
        run(True)
