"""Repetición histórica y evaluación de la política adicional sin reajustarla."""

import csv
import sys
from collections import Counter

import cv2 as cv
import torch
from capas66 import save, sha
from evaluar61 import score

from bancos75 import HERE, HOME, NEW  # isort: skip
from base74 import DEV, read

from evaluar75 import split
from filtro75 import watch
from politica_b75 import FROZEN, decide, verify
from referencia75 import PRIOR

MAIN = tuple(NEW)
from reserva75 import GROUP  # isort: skip


def judge(g):
    rows = watch(g)
    for r in rows:
        e, s = decide(r["event"], r["q"], r["x"], r["d"], r["judge"])
        if r["event"]:
            assert e == r["event"]
        r.update(new=e, why=s)
        r["74B"] = score(r, r["event"])
        r["75"] = score(r, e)
    return rows


def block(rows):
    out = split(rows, True)
    for v in out.values():
        v["75B"] = v.pop("75")
    return out


def replay(cases):
    from lector_b75 import LectorB75

    reader = LectorB75()
    token = {"t90": 3.5}
    assert (
        not reader.enabled
        and reader.medir(None, None, previo=token) is token
        and reader.medir(None, None, previo=None) is None
    )
    out = []
    for name in ("examen", "replica"):
        group = [r for r in cases if r["name"] == name]
        selected = [r for r in group if not r["event"] and r["new"]]
        selected.extend([r for r in group if r["event"]][:2])
        selected.extend(
            [r for r in group if not r["event"] and not r["new"] and r["d"]][:2]
        )
        old = {
            r["key"]: r["first"] for r in read(HOME / "series" / f"{GROUP}-{name}.json")
        }
        for r in selected:
            key = r["key"]
            folder = HOME / GROUP / name
            meta = next(
                a for a in read(folder / (str(r["seed"]) + ".json")) if a["key"] == key
            )
            p = folder / "clips" / (key + ".mp4")
            assert sha(p) == meta["sha"]
            obs = reader.analizar(p, previo=old[key])
            assert bool(obs["event"]) == bool(r["new"])
            delta = abs(obs["event"]["t90"] - r["new"]["t90"]) if r["new"] else 0.0
            assert delta < 1 / 30
            out.append(dict(key=key, delta=delta))
    return out


def record(r):
    row = {
        k: r[k] for k in ("group", "name", "seed", "key", "T", "mode", "case", "why")
    }
    row.update(
        {k: r["judge"][k] if r["judge"] else None for k in ("z", "minZ", "upper")}
    )
    for k in ("74B", "75B"):
        for field, value in r["75" if k == "75B" else k].items():
            row[k + "_" + field] = value
    return row


def main():
    verify()
    torch.set_num_threads(2)
    cv.setNumThreads(1)
    if "--prueba" in sys.argv:
        from predecir75 import main as predict

        predict([GROUP])
    source = {g: judge(g) for g in (*DEV, *PRIOR, *MAIN, GROUP)}
    current = source[GROUP]
    assert len(current) == 1792 and len({r["seed"] for r in current}) == 160
    past = sum([v for g, v in source.items() if g != GROUP], [])
    assert not ({r["seed"] for r in current} & {r["seed"] for r in past})
    original = read(HERE / "Resultados.json")["groups"]
    result = {g: block(r) for g, r in source.items()}
    for g in (*DEV, *PRIOR, *MAIN):
        for k in result[g]:
            assert result[g][k]["74B"] == original[g][k]["74B"]
    for label, groups in [
        ("pruebas75", MAIN),
        ("anteriores", PRIOR),
        ("desarrollo", DEV),
    ]:
        result[label] = block(sum([source[g] for g in groups], []))
    safe = not any(v["newFP"] for a in result.values() for v in a.values())
    a, b = (result[GROUP]["ordinarios"][k] for k in ("74B", "75B"))
    assert b["controls"] == 640 and b["crossings"] == 320
    assert (
        result[GROUP]["temprana"]["75B"]["controls"] == 320
        and result[GROUP]["reto"]["75B"]["controls"] == 512
    )
    passed = (
        safe
        and b["valid"] > a["valid"]
        and b["hit"] > a["hit"]
        and b["mae"] <= a["mae"]
    )
    print("criterios", safe, passed, flush=True)
    for g in ("pruebas75", "anteriores", "desarrollo", GROUP):
        d = result[g]
        print(
            g,
            [
                (k, d[k]["added"]["valid"], d[k]["added"]["hit"], len(d[k]["newFP"]))
                for k in d
            ],
            flush=True,
        )
    records = [record(r) for r in past + current]
    with (HERE / "ComparacionB.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    save(
        HERE / "ResultadosB.json",
        dict(
            policy=sha(FROZEN),
            groups=result,
            safety=safe,
            passed=passed,
            replay=replay(current),
            causes=dict(
                Counter(r["why"] for r in current if r["T"] and not r["event"])
            ),
        ),
    )


if __name__ == "__main__":
    main()
