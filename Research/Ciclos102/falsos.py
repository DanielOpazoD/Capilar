"""Identificar el evento atribuido a cada control y su alternativa antes de cualquier reajuste."""

from campo102 import ROOT, CACHE, read, write
from verificar import score


def check():
    path = ROOT / "r107"
    read(path / "Dictamen.json")
    ledger = []
    for tag, bank in [("", 107), ("Reto", "estres"), ("Deriva", "deriva")]:
        rows = read(path / f"Lecturas{tag}.json")
        for r in rows:
            e = r["event"]
            if not score(r, e)["fp"]:
                continue
            meta = read(CACHE / str(bank) / r["arm"] / f"{r['seed']}.json")[r["slot"]]
            assert meta["key"] == r["key"]
            on = meta.get("artifactStart82")
            twin = None
            if on is not None:
                ref = 3 if bank == 107 else 1
                twin = next(
                    u for u in rows if u["seed"] == r["seed"] and u["slot"] == ref
                )
                assert twin["T"] is None
            date = e["t90"] + e["onset"] - r["start"]
            ledger.append(
                dict(
                    bank=bank,
                    hand=r["seed"],
                    slot=r["slot"],
                    glove=r["glove"],
                    key=r["key"],
                    mode=r["mode"],
                    state=r["T"],
                    source82B=r["origin"],
                    estimate=e,
                    withdrawalError=e["onset"] - r["start"],
                    assignedDate=date,
                    ceiling=meta.get("ceiling"),
                    opticalOnset=on,
                    beforeArtifact=(date < on) if on is not None else None,
                    paired=twin["key"] if twin else None,
                    withoutArtifact=twin["event"] if twin else None,
                )
            )
    write(path / "Falsos.json", ledger)
    for r in ledger:
        print(
            r["bank"],
            r["hand"],
            r["slot"],
            round(r["assignedDate"], 3),
            r["opticalOnset"],
            r["withoutArtifact"],
        )


if __name__ == "__main__":
    check()
