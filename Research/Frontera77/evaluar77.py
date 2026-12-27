"""Score whole cohorts only after freezing choices."""

import sys
import csv
import json
from collections import Counter
import numpy as np
from evaluar61 import score, stats
from evaluar75 import interval
from modelo77 import PAST, TEST, CAL, TRAIN
from politica77 import revise, read
from rasgos77 import HERE, HOME, aligned
from inferir77 import sha


def stamp():
    return {
        str(p.relative_to(HERE)): sha(p)
        for p in [
            HERE / k
            for k in (
                "Plan.md",
                "red77.py",
                "entrenar77.py",
                "archivo77.py",
                "rasgos77.py",
                "modelo77.py",
                "inferir77.py",
                "politica77.py",
                "evaluar77.py",
                "lector77.py",
                "Politica.json",
                "Entrenamiento.json",
                "capa0.npz",
                "capa1.npz",
                "../Luz76/Politica.json",
            )
        ]
    }


def verify():
    if json.loads((HERE / "Sello.json").read_text()) != stamp():
        raise ValueError("Cambió el protocolo congelado")


def metrics(rows):
    result = {}
    for label in ("76", "Local", "SoloTiempo", "SoloAdmision", "77"):
        errors = [r[label] for r in rows]
        a = stats(list(zip(rows, errors, strict=True)))
        a.update(
            newFP=sum(s["fp"] and not r["76"]["fp"] for r, s in zip(rows, errors)),
            gain=sum(s["hit"] and not r["76"]["hit"] for r, s in zip(rows, errors)),
            lost=sum(r["76"]["hit"] and not s["hit"] for r, s in zip(rows, errors)),
        )
        signed = [r[label]["seconds"] - r["T"] for r in rows if r[label]["valid"]]
        a["bias"] = float(np.mean(signed)) if signed else None
        result[label] = a
    return result


def report(rows):
    a = metrics(rows)
    b, c = a["76"], a["77"]
    a["passes"] = bool(
        c["valid"] > b["valid"]
        and c["hit"] > b["hit"]
        and c["precision"] >= b["precision"]
        and c["mae"] <= b["mae"]
        and not c["newFP"]
    )
    a["noProfile"] = sum(r["T"] is not None and not r["profile"] for r in rows)
    a["missed"] = dict(Counter(r["why"] for r in rows if r["T"] and not r["profile"]))
    return a


def audit(rows):
    out = report(rows)

    def groups(fun):
        return {
            str(k): metrics([r for r in rows if fun(r) == k])
            for k in sorted(set(map(fun, rows)))
        }

    out["duration"] = groups(
        lambda r: (
            "control"
            if not r["T"]
            else str(np.searchsorted([3, 6, 8], r["T"], side="right"))
        )
    )
    for key in ("name", "mode", "glove"):
        out[key] = groups(lambda r: str(r[key]))
    out["ci"] = interval(
        [
            dict(
                group=r["group"],
                seed=r["seed"],
                T=r["T"],
                **{"74B": r["76"], "75": r["77"]},
            )
            for r in rows
        ]
    )
    return out


def run(g, policy):
    out = []
    for r in read(g):
        prior = r["new"]
        q = r["q"]
        proposal = r.get("proposal")
        new = revise(prior, q, proposal, policy)
        if prior:
            assert (new["onset"], new["at"]) == (prior["onset"], prior["at"])
        if new:
            assert 0 < new["t90"] <= 9.9 + 1e-6
        item = {
            k: r[k]
            for k in (
                "group",
                "name",
                "key",
                "seed",
                "T",
                "start",
                "case",
                "glove",
                "mode",
                "76",
                "why",
            )
        }
        item.update(
            profile=bool(proposal),
            at=new and new["at"],
            onset=new and new["onset"],
            review=new and new.get("reviewAt", new["at"]),
        )
        for name, method in [
            ("Local", (1, 0.5)),
            ("SoloTiempo", policy["time"]),
            ("77", None),
        ]:
            item[name] = score(r, revise(prior, q, proposal, policy, method))
        item["SoloAdmision"] = score(r, prior or new)
        if proposal:
            item["confidence"] = proposal[2]
            item["stable"] = proposal[1]
        out.append(item)
    return out


def write(rows, path):
    flat = []
    for r in rows:
        a = {}
        for k, v in r.items():
            if isinstance(v, dict):
                a.update({k + "_" + j: w for j, w in v.items()})
            else:
                a[k] = v
        flat.append(a)
    with path.open("w") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in flat for k in r)),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(flat)


def bench():
    result = {}
    for g in TEST:
        data = aligned(read(g))
        y = np.array(
            [r["T"] + r["start"] - r["q"]["start"] if r["T"] else -1 for r in data]
        )
        p = np.load(HOME / "datos" / (g + ".npz"))["p"]
        result[g] = {}
        from rasgos77 import describe

        for key, axis in [("familia", 1), ("vista", 3), ("perdida", 9), ("todas", 27)]:
            for i in range(3 if axis < 27 else 1):
                s = describe(p[:, np.arange(27) // axis % 3 == i].mean(1))
                pos = y > 0
                brier = np.mean((s[:, 0] - pos) ** 2)
                d = np.abs(s[pos, 1:4] - y[pos, None])
                result[g][key + str(i)] = dict(
                    n=len(y),
                    positives=int(pos.sum()),
                    brier=float(brier),
                    mae=d.mean(0).tolist(),
                    hits=(d < 0.5).sum(0).tolist(),
                    slow=int((y >= 8).sum()),
                    bias=(s[y >= 8, 1:4] - y[y >= 8, None]).mean(0).tolist(),
                )
    return result


def save(name, d):
    (HERE / name).write_text(
        json.dumps(d, indent=1, allow_nan=False, ensure_ascii=False)
    )


def main():
    policy = json.loads((HERE / "Politica.json").read_text())
    if sys.argv[1] == "sellar":
        rows = [r for g in PAST for r in run(g, policy)]
        assert len(rows) == 44320 and report(rows)["77"]["newFP"] == 0
        save(
            "Desarrollo.json",
            {
                k: report([r for r in rows if r["group"] in groups])
                for k, groups in [("entrena", TRAIN), ("calibra", CAL), ("total", PAST)]
            },
        )
        write(rows, HOME / "Desarrollo.csv")
        assert not (HERE / "Sello.json").exists()
        save("Sello.json", stamp())
        return
    verify()
    a, b = [run(g, policy) for g in TEST]
    assert len(a) == 1792 and len(b) == 2240
    assert len({r["seed"] for r in a + b}) == 360
    assert len(set((r["group"], r["name"], r["key"]) for r in a + b)) == len(a + b)
    result = {k: audit(rows) for k, rows in zip((*TEST, "total"), (a, b, a + b))}
    result["approve"] = (
        all(result[k]["passes"] for k in TEST)
        and result["total"]["ci"]["precision"][0] > 0
        and result["total"]["ci"]["coverage"][0] > 0
        and result["total"]["ci"]["mae"][1] < 0
    )
    save("Resultados.json", result)
    save("Ablacion.json", bench())
    write(a + b, HERE / "Comparacion.csv")


if __name__ == "__main__":
    main()
