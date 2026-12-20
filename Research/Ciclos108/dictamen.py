from campo108 import ROOT, write, read
from verificar import decision
from medir import score


def describe(rows):
    changes = []
    for r in rows:
        a, b = [score(r, r[k]) for k in ["base", "event"]]
        if a["t"] == b["t"] and a["fp"] == b["fp"]:
            continue
        changes.append(
            dict(
                seed=r["seed"],
                slot=r["slot"],
                key=r["key"],
                reference=r["T"],
                old=a["t"],
                new=b["t"],
                deltaHit=int(b["hit"]) - int(a["hit"]),
                deltaFP=int(b["fp"]) - int(a["fp"]),
            )
        )
    return dict(
        affectedHands=len({r["seed"] for r in changes}),
        gainHands=len({r["seed"] for r in changes if r["deltaHit"] == 1}),
        lossHands=len({r["seed"] for r in changes if r["deltaHit"] == -1}),
        changes=changes,
    )


if __name__ == "__main__":
    path = ROOT / "r113"
    data = {
        k or "principal": describe(read(path / f"Lecturas{k}.json"))
        for k in ("", "Reto", "Deriva")
    }
    data["cumple"] = decision()
    write(path / "Dictamen.json", data)
    print("Cumple el protocolo:", data["cumple"])
