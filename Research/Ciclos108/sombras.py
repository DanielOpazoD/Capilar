"""Contrastes preespecificados de las tres reglas y de sus aperturas sin veto."""

import torch
import numpy as np
from campo108 import ROOT, read, write
from motor108 import dataset, fixed, inference
from evidencia108 import sigmoid
from verificar import score


def summary(rows, events):
    records = [score(r, e) for r, e in zip(rows, events)]

    def table(mask):
        positives = [i for i in mask if rows[i]["T"] is not None]
        errors = [records[i]["error"] for i in mask if records[i]["valid"]]
        new = [
            rows[i]["key"]
            for i in mask
            if records[i]["fp"] and not score(rows[i], rows[i]["anchor"])["fp"]
        ]
        return dict(
            n=len(mask),
            positive=len(positives),
            valid=len(errors),
            hit=sum(x < 0.5 for x in errors),
            mae=float(np.mean(errors)) if errors else None,
            fp=sum(records[i]["fp"] for i in mask),
            newFP=new,
        )

    return dict(
        all=table(list(range(len(rows)))),
        slow=table([i for i, r in enumerate(rows) if (r["T"] or 0) >= 6]),
    )


def compare():
    path = ROOT / "r113"
    read(path / "Dictamen.json")
    champion = read(path / "Cierre.json")["champion"]
    results = {}
    for bank, suffix in [(113, ""), ("estres", "Reto"), ("deriva", "Deriva")]:
        rows, a = dataset(bank)
        readers = {85: a.anchor}
        raw = {}
        label = np.array([r["T"] is not None for r in rows if r["idx"] is not None])
        for k in (109, 110, 111):
            nets, p, module = fixed(k)
            out = inference(module, nets, a)
            b = readers[p["previous"]]
            readers[k] = module.apply(a, b, out, p)[0]
            alt = dict(p, cuts=read(ROOT / f"r{k}/Desarrollo.json")["initialCuts"])
            readers[f"{k}_sin_veto"] = module.apply(a, b, out, alt)[0]
            z = sigmoid(out[0][:, :, -1]).mean(1)
            raw[k] = dict(
                n=len(z),
                brier=float(((label - z) ** 2).mean()),
                votesInControls=int((z[~label] > 0.5).sum()),
                votesInRecoveries=int((z[label] > 0.5).sum()),
            )
        stats = {}
        for name, events in readers.items():
            full = [
                events[r["idx"]] if r["idx"] is not None else r["origin"] for r in rows
            ]
            if name == champion:
                expected = read(path / f"Lecturas{suffix}.json")
                assert [(r["key"], r["event"]) for r in expected] == [
                    (r["key"], e) for r, e in zip(rows, full)
                ]
            stats[name] = summary(rows, full)
        cases = [
            dict(
                key=r["key"],
                t=r["T"],
                events={
                    k: values[r["idx"]] if r["idx"] is not None else r["origin"]
                    for k, values in readers.items()
                },
            )
            for r in rows
        ]
        write(path / f"Alternativas{suffix}.json", cases)
        results[bank] = dict(stats=stats, raw=raw)
    write(path / "Sombras.json", results)


if __name__ == "__main__":
    torch.set_num_threads(1)
    compare()
