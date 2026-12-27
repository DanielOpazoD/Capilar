"""79B, exploración posterior a los dos exámenes. No modifica el análisis sellado."""

import json
import csv
import argparse
from pathlib import Path
import torch
from lector78 import Lector78
from lector79 import single, load, predict, features, vote, accept, HERE
from examen79 import save, verify
from inferir78 import HOME, sha
from evaluar61 import stats, score


class Lector79B(Lector78):
    def __init__(self):
        super().__init__()
        verify()
        self.models79 = load()
        self.rule79 = json.loads((HERE / "Politica.json").read_text())
        self.enabled = False

    def muestra(self, path, t, x, *, previo=None):
        row = super().muestra(path, t, x, previo=previo)
        row["previous78"] = row["event"]
        if row["event"]:
            row["reason79B"] = "conservada"
            return row
        m = single(path, row)
        if m is None:
            row["reason79B"] = "sin perfil"
            return row
        p = predict(self.models79, m[None])
        z = vote(features(m[None], p), p)[0]
        event, why = accept(None, row["quality74"], z, self.rule79)
        row.update(event=event, reason79B=why, extra=event)
        return row


def assess():
    verify()
    reader = Lector79B()
    assert not reader.enabled
    allrows = []
    seen = []
    for name in ["Comparacion", "Replica"]:
        with (HERE / (name + ".csv")).open() as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            g = r["group"]
            r["T"] = float(r["T"]) if r["T"] else None
            r["start"] = float(r["start"]) if r["start"] else None
            k = "78" if r["78_seconds"] else "79"
            if r["78_seconds"] and r["79_seconds"]:
                assert r["78_seconds"] == r["79_seconds"]
            e = (
                dict(t90=float(r[k + "_seconds"]), at=float(r[k + "_at"]))
                if r[k + "_seconds"]
                else None
            )
            r["result"] = score(r, e)
            assert r["result"]["fp"] == (r["78_fp"] == "True" or r["79_fp"] == "True")
            if e and not r["77C_seconds"]:
                check = dict(
                    group=g,
                    key=r["key"],
                    clock=k,
                    point=e["t90"],
                    error=r["result"]["error"],
                )
                if r["name"] in ("examen", "replica"):
                    path = HOME / g / r["name"] / "clips" / (r["key"] + ".mp4")
                    src = json.loads(
                        (HOME / "series" / f"{g}-{r['name']}.json").read_text()
                    )
                    metadata = json.loads(
                        (path.parents[1] / (r["seed"] + ".json")).read_text()
                    )
                    assert sha(path) == next(
                        a["sha"] for a in metadata if a["key"] == r["key"]
                    )
                    prior = next(a["first"] for a in src if a["key"] == r["key"])
                    z = reader.analizar(path, previo=prior)
                    assert z["event"] and abs(z["event"]["t90"] - e["t90"]) < 1 / 30
                    check["reread"] = z["event"]["t90"]
                seen.append(check)
        allrows.extend(rows)
    d = dict(readings=seen)
    for key, subset in [
        ("principal", allrows[:2240]),
        ("replica", allrows[2240:]),
        ("total", allrows),
    ]:
        d[key] = dict(
            all=stats([(r, r["result"]) for r in subset]),
            slow=stats([(r, r["result"]) for r in subset if (r["T"] or 0) >= 6]),
            newFP=[
                r["key"] for r in subset if r["result"]["fp"] and r["77C_fp"] != "True"
            ],
        )
    save("Exploratorio.json", d)


if __name__ == "__main__":
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description="Capilar 79B. Solo investigación.")
    parser.add_argument("video", nargs="?", type=Path)
    args = parser.parse_args()
    if args.video:
        if not args.video.is_file():
            parser.error("No se encuentra el archivo")
        row = Lector79B().analizar(args.video)
        print(
            json.dumps(
                dict(
                    experimental=True,
                    t90=row["event"] and row["event"]["t90"],
                    motivo=row["reason79B"],
                )
            )
        )
    else:
        assess()
