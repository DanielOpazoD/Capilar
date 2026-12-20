"""Una sola política primaria. Conservar todas las primeras decisiones de 77C."""

import json, sys
from collections import Counter
import numpy as np
import torch
import datos79 as data
from datos79 import EXAM, TRAIN, DEV, CAL, PAST, HOME, HERE, sha
from experto79 import vote, accept
from evaluar61 import score, stats
from evaluar75 import interval
import csv
import inferir78 as old
import puerta78 as prev
from perfiles79 import describe

LABELS = ("77C", "78", "79")
files = [
    "Plan.md",
    "replicar79.py",
    "Replica.md",
    "detalle79.py",
    "Parche.json",
    "camara79.py",
    "ventanas79.py",
    "revisiones79.py",
    "Metodo.md",
    "perfiles79.py",
    "datos79.py",
    "experto79.py",
    "examen79.py",
    "lector79.py",
    "inferir79.py",
    "entrenar79.py",
    "red79.py",
    "Entrenamiento.json",
    "experto.npz",
    "Politica.json",
    "banco79.py",
    "../Observacion78/Sello.json",
]


def save(name, value):
    (HERE / name).write_text(
        json.dumps(value, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )


def stamp():
    return {k: sha(HERE / k) for k in files}


def verify():
    import examen78

    examen78.verify()
    if json.loads((HERE / "Sello.json").read_text()) != stamp():
        raise ValueError("La política no coincide con el sello")


def predictions(g):
    # Keep each older reader's actual emission time.
    rows = data.records(g)
    r, x, p = data.bank([g])
    v = vote(x, p)
    old_rule = json.loads((old.HERE / "Politica.json").read_text())
    rule = json.loads((HERE / "Politica.json").read_text())
    if g == EXAM:
        u = data.ref.entrada(g)["x"]
        z = old.predict(old.load(old.device()), u)
        a = prev.design(u, z)
        np.savez(HOME / (g + "-ref78.npz"), p=z)
    else:
        with np.load(old.HOME / f"{g}-78.npz") as f:
            a, z = f["a"], f["p"]
    prior = prev.proposals(a, z)
    internal = np.column_stack(
        [
            describe(t.mean(1))[:, [0, 2]]
            for t in (z, p[:, :9], p[:, 9:18], p[:, 18:], p)
        ]
    )
    bykey = {
        s["key"]: (i, j, k) for s, i, j, k in zip(r, v, prior, internal, strict=True)
    }
    assert len(bykey) == len(r)
    out = []
    for row in rows:
        vid = row["key"]
        v79, v78, aux = bykey.get(vid, (None, None, None))
        before = row["prior"]
        event78 = prev.accept(before, row["q"], v78, bool(row["z"]), old_rule)
        event, reason = accept(before, row["q"], v79, rule)
        if before:
            assert before is event
        if event:
            assert 0 < event["t90"] <= 10
        item = {
            k: row[k]
            for k in ("group", "name", "key", "seed", "T", "start", "mode", "glove")
        }
        item.update(
            reason=reason,
            signal=aux is not None,
            onset=row["q"]["start"] if row["q"] else None,
            confidence=None if v79 is None else float(v79[1]),
        )
        for i, n in enumerate(("ref78", "reloj", "zonas", "camara", "mezcla")):
            item[n + "_p"] = None if aux is None else float(aux[2 * i])
            item[n + "_med"] = None if aux is None else float(aux[2 * i + 1])
        for label, reading in zip(LABELS, (before, event78, event), strict=True):
            item[label] = score(row, reading)
            item[label]["at"] = reading and reading["at"]
        out.append(item)
    return out


def report(rows):
    r = {k: stats([(s, s[k]) for s in rows]) for k in LABELS}
    r["newFP"] = [s["key"] for s in rows if s["79"]["fp"] and not s["77C"]["fp"]]
    r["newVs78"] = [s["key"] for s in rows if s["79"]["fp"] and not s["78"]["fp"]]
    r["added"] = [s["key"] for s in rows if s["reason"] == "adicional"]
    return r


def ci(rows):
    return interval(
        [
            dict(
                group=r["group"],
                seed=r["seed"],
                T=r["T"],
                **{"74B": r["77C"], "75": r["79"]},
            )
            for r in rows
        ]
    )


def diagnostics(rows):
    # All internal times are conditional clocks, not outputs.
    subset = [r for r in rows if r["signal"]]
    slow = [r for r in subset if (r["T"] or 0) >= 6]
    res = dict(rows=len(subset), slow=len(slow))
    for n in ("ref78", "reloj", "zonas", "camara", "mezcla"):
        e = np.array([r[n + "_med"] - r["T"] for r in slow])
        probs = np.array([r[n + "_p"] for r in subset])
        target = np.array(
            [
                r["T"] is not None and r["start"] + r["T"] <= r["onset"] + 9.75
                for r in subset
            ]
        )
        res[n] = dict(
            brier=float(np.mean((probs - target) ** 2)),
            mae=float(abs(e).mean()),
            hit=int((abs(e) < 0.5).sum()),
            bias=float(e.mean()),
            negative90=int(((~target) & (probs >= 0.90)).sum()),
        )
    return res


def detail(rows):
    from scipy.stats import beta

    r = report(rows)
    for key in ("name", "mode", "glove"):
        r[key] = {
            str(k): report([x for x in rows if x[key] == k])
            for k in sorted({x[key] for x in rows}, key=str)
        }
    r["duration"] = {
        str(lo): report([x for x in rows if x["T"] and lo <= x["T"] < hi])
        for lo, hi in ((0, 3), (3, 6), (6, 8), (8, 10))
    }
    slow = [x for x in rows if (x["T"] or 0) >= 6]
    r["slow"] = report(slow)
    for s, block in [(rows, r), (slow, r["slow"])]:
        block["interval"] = ci(s)
        block["reasons"] = dict(Counter(x["reason"] for x in s if x["T"]))
        a, b = block["77C"], block["79"]
        block["passes"] = bool(
            not r["newFP"]
            and b["valid"] > a["valid"]
            and b["hit"] > a["hit"]
            and b["precision"] >= a["precision"]
            and b["mae"] <= a["mae"]
        )
    r["internal"] = diagnostics(rows)
    n = len({x["seed"] for x in rows})
    k = len({x["seed"] for x in rows if x["key"] in r["newFP"]})
    r["risk"] = dict(
        hands=n,
        newHands=k,
        upper95=float(beta.ppf(0.95, k + 1, n - k)) if k < n else 1.0,
    )
    return r


def seal():
    assert not (HERE / "Sello.json").exists()
    logs = {}
    for g in PAST:
        rows = predictions(g)
        logs[g] = dict(comparison=report(rows), internal=diagnostics(rows))
        assert not logs[g]["comparison"]["newFP"]
    save("Desarrollo.json", logs)
    save("Sello.json", stamp())


def evaluate():
    verify()
    bank = old.HOME / EXAM
    for k, v in json.loads((bank / "intermedios79.json").read_text()).items():
        assert sha(old.HOME / k) == v
    data.prepare([EXAM])
    rows = predictions(EXAM)
    assert len(rows) == len({r["key"] for r in rows}) == 2240
    assert len({r["seed"] for r in rows}) == 200
    assert sum(r["T"] is not None for r in rows) == 400
    assert sum((r["T"] or 0) >= 6 for r in rows) == 200
    save("Banco.json", json.loads((bank / "sello.json").read_text()))
    write(rows)
    save("Resultados.json", detail(rows))


def write(rows, dest="Comparacion.csv"):
    flat = []
    for row in rows:
        d = {}
        for k, v in row.items():
            if isinstance(v, dict):
                d.update({k + "_" + name: s for name, s in v.items()})
            else:
                d[k] = v
        flat.append(d)
    with (HERE / dest).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(flat)


if __name__ == "__main__":
    torch.set_num_threads(2)
    {"sellar": seal, "prueba": evaluate}[sys.argv[1]]()
